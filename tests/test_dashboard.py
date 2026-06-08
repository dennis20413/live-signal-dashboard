"""
test_dashboard.py
=================
Validates the signal engine and the paper-trading accounting.

Run:  python tests/test_dashboard.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import numpy as np
import pandas as pd

from data_loader import synthetic_panel
from signals import score_universe, score_stock
from paper_trading import PaperPortfolio


def test_signals_are_valid_actions():
    prices = synthetic_panel(seed=50)
    sig = score_universe(prices)
    assert set(sig["Action"]).issubset({"BUY", "HOLD", "SELL"})
    assert sig["Composite"].between(-1, 1).all()


def test_uptrend_scores_positive():
    """A clean uptrend should yield a positive composite (BUY-leaning)."""
    dates = pd.bdate_range("2024-01-01", periods=120)
    prices = pd.Series(100 * (1 + np.linspace(0, 0.5, 120)), index=dates)
    sig = score_stock("UP", prices)
    assert sig.composite > 0


def test_paper_account_conserves_cash_on_buy():
    """After a buy, cash + holdings (at cost) should not exceed starting cash."""
    port = PaperPortfolio(cash=10_000.0, cost_bps=0.0, max_positions=5)
    port.buy("XYZ", price=100.0, target_value=5_000.0)
    # 50 shares * 100 = 5000 spent, 5000 cash left.
    assert port.positions["XYZ"] == 50
    assert abs(port.cash - 5_000.0) < 1e-6


def test_paper_sell_returns_cash():
    port = PaperPortfolio(cash=10_000.0, cost_bps=0.0, max_positions=5)
    port.buy("XYZ", price=100.0, target_value=5_000.0)
    port.sell("XYZ", price=110.0)
    # Sold 50 shares at 110 = 5500; plus 5000 leftover = 10500.
    assert abs(port.cash - 10_500.0) < 1e-6
    assert "XYZ" not in port.positions


def test_paper_respects_max_positions():
    port = PaperPortfolio(cash=1_000_000.0, cost_bps=0.0, max_positions=2)
    for t in ["A", "B", "C", "D"]:
        port.buy(t, price=100.0, target_value=100_000.0)
    assert len(port.positions) <= 2


if __name__ == "__main__":
    test_signals_are_valid_actions()
    test_uptrend_scores_positive()
    test_paper_account_conserves_cash_on_buy()
    test_paper_sell_returns_cash()
    test_paper_respects_max_positions()
    print("All tests passed - signal engine and paper accounting are correct.")
