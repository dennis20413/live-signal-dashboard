"""
run_dashboard.py
================
Generate end-of-day signals for a US-equity universe and (optionally) run a
paper-trading simulation over the available history.

RESEARCH / ANALYSIS TOOL ONLY. Produces signals and a simulated paper account.
It does NOT place real orders and is NOT investment advice.

Usage:
    python run_dashboard.py                          # synthetic universe
    python run_dashboard.py --live                   # live Yahoo data (default universe)
    python run_dashboard.py --live --tickers AAPL MSFT NVDA --period 1y
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pandas as pd

from data_loader import fetch_live, synthetic_panel, DEFAULT_UNIVERSE
from signals import score_universe
from paper_trading import PaperPortfolio


def main() -> None:
    p = argparse.ArgumentParser(description="US-equity signal dashboard (research tool).")
    p.add_argument("--live", action="store_true", help="Fetch live data from Yahoo! Finance.")
    p.add_argument("--tickers", nargs="+", help="Universe (defaults to a large-cap set).")
    p.add_argument("--period", default="1y", help="History to fetch when --live.")
    p.add_argument("--paper", action="store_true", help="Run a paper-trading simulation.")
    p.add_argument("--cash", type=float, default=100_000.0)
    args = p.parse_args()

    if args.live:
        prices = fetch_live(args.tickers, period=args.period)
        source = "LIVE (Yahoo! Finance)"
    else:
        prices = synthetic_panel(tickers=args.tickers)
        source = "SYNTHETIC (sample)"

    # Latest end-of-day signals.
    signals = score_universe(prices)
    print(f"\nUS-Equity Signal Dashboard — {source}")
    print(f"As of {prices.index[-1].date()}  |  {len(prices.columns)} stocks\n")
    print(signals.to_string())
    print("\n*** RESEARCH TOOL ONLY — signals are not orders and not investment advice. ***")

    if args.paper:
        print("\nRunning paper-trading simulation over available history...")
        port = PaperPortfolio(cash=args.cash, max_positions=5)
        # Walk forward: recompute signals on an expanding window, rebalance weekly.
        dates = prices.index
        start = 60
        for i in range(start, len(dates), 5):
            window = prices.iloc[: i + 1]
            sig = score_universe(window)
            current_prices = prices.iloc[i].to_dict()
            port.rebalance(sig, current_prices)

        final_val = port.history[-1] if port.history else args.cash
        ret = final_val / args.cash - 1.0
        print(f"  start cash    : ${args.cash:,.0f}")
        print(f"  final value   : ${final_val:,.0f}")
        print(f"  total return  : {ret*100:.1f}%")
        print(f"  open positions: {list(port.positions)}")
        print("\n  (Paper simulation — hypothetical, gross of taxes/slippage.)")


if __name__ == "__main__":
    main()
