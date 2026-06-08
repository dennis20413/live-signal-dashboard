"""
paper_trading.py
================
A simple PAPER-TRADING portfolio: it simulates buying and selling on signals
using virtual cash. No real orders, no real money — a sandbox to track how a
signal set would have evolved a hypothetical account.

Mechanics:
  * Start with `initial_cash`.
  * On BUY, allocate an equal slice of current equity to the name (if not held).
  * On SELL, liquidate the position.
  * A per-trade cost (bps) is applied. Mark-to-market each step.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class PaperPortfolio:
    cash: float
    positions: dict = field(default_factory=dict)        # ticker -> shares
    cost_bps: float = 5.0
    max_positions: int = 10
    history: list = field(default_factory=list)          # equity over time

    def value(self, prices: dict) -> float:
        """Mark-to-market portfolio value given current prices."""
        holdings = sum(sh * prices.get(t, 0.0) for t, sh in self.positions.items())
        return self.cash + holdings

    def _charge(self, notional: float) -> float:
        return abs(notional) * (self.cost_bps / 10_000.0)

    def buy(self, ticker: str, price: float, target_value: float) -> None:
        if ticker in self.positions or price <= 0:
            return
        if len(self.positions) >= self.max_positions:
            return
        shares = target_value // price
        if shares <= 0:
            return
        notional = shares * price
        cost = self._charge(notional)
        if notional + cost > self.cash:
            return
        self.cash -= notional + cost
        self.positions[ticker] = shares

    def sell(self, ticker: str, price: float) -> None:
        if ticker not in self.positions or price <= 0:
            return
        shares = self.positions.pop(ticker)
        notional = shares * price
        self.cash += notional - self._charge(notional)

    def rebalance(self, signals: pd.DataFrame, prices: dict) -> None:
        """
        Apply one step of signals: sell names flagged SELL, buy names flagged
        BUY (equal-weight target across allowed positions).
        """
        # Sell first to free up cash.
        for ticker in list(self.positions):
            action = signals.loc[ticker, "Action"] if ticker in signals.index else "HOLD"
            if action == "SELL":
                self.sell(ticker, prices.get(ticker, 0.0))

        buys = signals[signals["Action"] == "BUY"].index.tolist()
        open_slots = self.max_positions - len(self.positions)
        if buys and open_slots > 0:
            equity = self.value(prices)
            target = equity / self.max_positions
            for ticker in buys[:open_slots]:
                self.buy(ticker, prices.get(ticker, 0.0), target)

        self.history.append(self.value(prices))
