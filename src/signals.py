"""
signals.py
==========
Signal engine that scores a universe of US equities using several of the
strategies developed across the rest of the portfolio, then blends them into a
single per-stock view: BUY / HOLD / SELL.

This is a RESEARCH / ANALYSIS tool. It produces signals and analytics only — it
does NOT place orders and is NOT investment advice.

Signals implemented (all from price data alone):
  * trend      - fast/slow moving-average state
  * momentum   - trailing return sign
  * mean_rev   - rolling z-score reversion
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class StockSignal:
    ticker: str
    last_price: float
    trend: float          # -1 / 0 / +1
    momentum: float
    mean_rev: float
    composite: float      # blended score in [-1, +1]
    action: str           # BUY / HOLD / SELL

    def as_row(self) -> dict:
        return {
            "Ticker": self.ticker,
            "Price": round(self.last_price, 2),
            "Trend": self.trend,
            "Momentum": self.momentum,
            "MeanRev": self.mean_rev,
            "Composite": round(self.composite, 2),
            "Action": self.action,
        }


def _trend_signal(prices: pd.Series, fast: int = 20, slow: int = 50) -> float:
    if len(prices) < slow:
        return 0.0
    fast_ma = prices.tail(fast).mean()
    slow_ma = prices.tail(slow).mean()
    return 1.0 if fast_ma > slow_ma else -1.0


def _momentum_signal(prices: pd.Series, lookback: int = 60) -> float:
    if len(prices) < lookback + 1:
        return 0.0
    ret = prices.iloc[-1] / prices.iloc[-lookback - 1] - 1.0
    return float(np.sign(ret))


def _mean_rev_signal(prices: pd.Series, window: int = 20, z_entry: float = 1.0) -> float:
    if len(prices) < window:
        return 0.0
    recent = prices.tail(window)
    z = (prices.iloc[-1] - recent.mean()) / recent.std() if recent.std() else 0.0
    if z < -z_entry:
        return 1.0       # oversold -> reversion up
    if z > z_entry:
        return -1.0      # overbought -> reversion down
    return 0.0


def score_stock(
    ticker: str,
    prices: pd.Series,
    weights: dict[str, float] | None = None,
    buy_threshold: float = 0.34,
) -> StockSignal:
    """Score a single stock and assign a BUY/HOLD/SELL action."""
    weights = weights or {"trend": 0.4, "momentum": 0.4, "mean_rev": 0.2}

    trend = _trend_signal(prices)
    mom = _momentum_signal(prices)
    mr = _mean_rev_signal(prices)

    composite = (
        weights["trend"] * trend
        + weights["momentum"] * mom
        + weights["mean_rev"] * mr
    )

    if composite >= buy_threshold:
        action = "BUY"
    elif composite <= -buy_threshold:
        action = "SELL"
    else:
        action = "HOLD"

    return StockSignal(
        ticker=ticker, last_price=float(prices.iloc[-1]),
        trend=trend, momentum=mom, mean_rev=mr,
        composite=float(composite), action=action,
    )


def score_universe(price_panel: pd.DataFrame, **kwargs) -> pd.DataFrame:
    """Score every column (stock) in a price panel; return a tidy signal table."""
    rows = [score_stock(t, price_panel[t].dropna(), **kwargs).as_row()
            for t in price_panel.columns]
    df = pd.DataFrame(rows).set_index("Ticker")
    return df.sort_values("Composite", ascending=False)
