# US-Equity Signal Dashboard & Paper-Trading Engine

A research tool that fetches **real US-equity data**, scores a universe of stocks
with a blend of systematic strategies, and outputs clear **BUY / HOLD / SELL**
signals — plus a **paper-trading** simulator to track how those signals would
have evolved a hypothetical account.

It ties together the strategies built across this portfolio (trend, momentum,
mean reversion) into a single, live-data-ready pipeline.

> ## ⚠️ Important
> **This is a research and analysis tool only.** It generates signals and a
> *simulated* (virtual-cash) paper account. It does **not** connect to a broker,
> does **not** place real orders, and is **not** investment advice. Public,
> simple strategies should not be expected to be profitable in live markets;
> real trading involves costs, slippage, taxes, and risk not modeled here.

---

## 🧠 What it does

1. **Fetch** recent daily prices for a US-equity universe (Yahoo! Finance).
2. **Score** each stock by blending three signals into a composite in [-1, +1]:
   - **Trend** — fast vs slow moving-average state
   - **Momentum** — trailing return sign
   - **Mean reversion** — rolling z-score
3. **Classify** each name as BUY / HOLD / SELL by composite threshold.
4. **Paper-trade** (optional) — walk forward through history, rebalancing a
   virtual equal-weight portfolio on the signals, net of transaction costs.

## 📊 Example output

```
US-Equity Signal Dashboard — SYNTHETIC (sample)
         Price  Trend  Momentum  MeanRev  Composite Action
AAPL    170.46    1.0       1.0      0.0        0.8    BUY
TSLA    150.05    1.0       1.0      0.0        0.8    BUY
MSFT    123.82    1.0       1.0     -1.0        0.6    BUY
...
NVDA     96.09    1.0      -1.0      0.0        0.0   HOLD

Paper-trading simulation:
  start cash   : $100,000
  final value  : $121,697   (hypothetical, gross of taxes/slippage)
```

## ⚙️ Install & run

```bash
pip install -r requirements.txt

# Offline demo on synthetic data
python examples/run_dashboard.py --paper

# Live US-equity data (default large-cap universe)
python examples/run_dashboard.py --live --paper

# Custom universe
python examples/run_dashboard.py --live --tickers AAPL MSFT NVDA V JPM --period 1y
```

```python
from data_loader import fetch_live
from signals import score_universe

prices = fetch_live(["AAPL", "MSFT", "NVDA"], period="1y")
print(score_universe(prices))
```

## 🛡️ Design notes

- **Composite, not a single rule** — blends three independent signals, reducing
  reliance on any one.
- **Paper trading respects costs and position limits** — equal-weight, capped
  number of holdings, per-trade cost in bps.
- **Walk-forward signals** — the simulation recomputes signals on an expanding
  window, so it does not peek at future data.
- **Explicit disclaimers** — the tool repeatedly states it is research-only.

## ✅ Validation

```bash
python tests/test_dashboard.py
```

Confirms signals are valid actions in range, an uptrend scores positive, and the
paper-account cash accounting is exact on buys, sells, and position limits.

## 🗂️ Project layout

```
src/
  signals.py        # trend/momentum/mean-reversion blend -> BUY/HOLD/SELL
  paper_trading.py  # virtual-cash portfolio with costs & position limits
  data_loader.py    # Yahoo! Finance live fetch + synthetic panel
examples/
  run_dashboard.py  # signal table + optional paper-trading simulation
tests/
  test_dashboard.py # signal validity + paper-accounting checks
```

## 🔭 Roadmap
- [ ] Add factor and GARCH-risk overlays from the sibling projects
- [ ] Position sizing by volatility (risk targeting)
- [ ] Streamlit web UI for an interactive dashboard

---
**Author:** Dennis Chen (陳雲皓) · [LinkedIn](https://linkedin.com/in/dennischen2507) · [GitHub](https://github.com/dennis20413)
