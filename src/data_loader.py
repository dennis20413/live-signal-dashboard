"""
data_loader.py
==============
Fetch US equity price data from Yahoo! Finance for the signal dashboard, or
generate a synthetic multi-stock panel for offline demos and tests.

`fetch_live()` pulls recent daily data suitable for end-of-day signal generation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# A small, liquid large-cap universe for demos.
DEFAULT_UNIVERSE = ["AAPL", "MSFT", "GOOG", "AMZN", "NVDA", "META", "TSLA", "V", "JPM", "WMT"]


def fetch_live(tickers: list[str] | None = None, period: str = "1y") -> pd.DataFrame:
    """
    Download recent daily close prices for a US-equity universe.
    Requires yfinance. `period` examples: '6mo', '1y', '2y'.
    """
    try:
        import yfinance as yf
    except ImportError as exc:  # pragma: no cover
        raise ImportError("pip install yfinance to fetch live data") from exc

    tickers = tickers or DEFAULT_UNIVERSE
    raw = yf.download(tickers, period=period, progress=False)
    close = raw["Close"].dropna(how="all")
    return close[tickers] if set(tickers).issubset(close.columns) else close


def synthetic_panel(n: int = 400, tickers: list[str] | None = None, seed: int = 50) -> pd.DataFrame:
    """Synthetic multi-stock price panel for offline use."""
    rng = np.random.default_rng(seed)
    tickers = tickers or DEFAULT_UNIVERSE
    dates = pd.bdate_range("2024-06-03", periods=n)

    market = rng.normal(0.0003, 0.009, (n, 1))
    cols = {}
    for i, t in enumerate(tickers):
        beta = 0.7 + 0.1 * (i % 6)
        drift = rng.uniform(-0.0002, 0.0006)
        idio = rng.normal(0, 0.012, n)
        daily = drift + beta * market[:, 0] + idio
        cols[t] = 100.0 * np.exp(np.cumsum(daily))

    return pd.DataFrame(cols, index=dates)
