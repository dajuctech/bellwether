"""STEP 4b - Backtest the strategy and count the money.

Two simulations:
  simulate_basic    -> $100 on every buy signal, minus fees.
  simulate_advanced -> a $10,000 pot, reinvested, with top_k / stop-loss /
                       take-profit / buy-cheaper rules.
Both report CAGR.
"""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd
from .features import TARGET
from .utils import get_logger

log = get_logger()


def cagr(start: float, end: float, years: float) -> float:
    """Compound Annual Growth Rate: the steady yearly % that turns start into end."""
    if start <= 0 or years <= 0:
        return 0.0
    return (end / start) ** (1 / years) - 1


def simulate_basic(cfg: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Invest $100 per buy signal on the test set; subtract 0.2% fees."""
    test = df[(df["split"] == "test") & df["growth_future_30d"].notna()]
    years = max(1e-9, (test["Date"].max() - test["Date"].min()).days / 365.25)
    h = cfg["horizon_days"]
    rows = []
    for name in ["decision_tree", "random_forest"]:
        trades = test[test[f"buy_{name}"] == 1]
        gross = float((100 * (trades["growth_future_30d"] - 1)).sum())
        fees = float(100 * cfg["simulation"]["fees"] * len(trades))
        net = gross - fees
        # Capital needed: $100 x horizon x the busy-day number of trades.
        # Each $100 is tied up for `h` trading days, so on busy days many run at once.
        per_day = trades.groupby("Date").size()
        q75 = float(per_day.quantile(0.75)) if len(per_day) else 1.0
        capital = 100 * h * max(1.0, q75)
        rows.append({"strategy": name, "trades": len(trades), "gross": round(gross, 1),
                     "fees": round(fees, 1), "net": round(net, 1), "capital": round(capital),
                     "cagr": round(cagr(capital, capital + net, years), 4)})
    return pd.DataFrame(rows)


@dataclass
class SimulationParams:
    initial_capital: float = 10000.0
    fees: float = 0.002
    top_k: int = 5
    stop_loss: float = 0.80
    take_profit: float = 1.15
    lower_entry: float = 0.99


def simulate_advanced(cfg: dict, df: pd.DataFrame) -> dict:
    """A reinvesting portfolio with risk rules, walked day by day.

    Hold up to top_k stocks, split cash evenly, buy only if the next day dips to
    lower_entry, and sell on stop-loss, take-profit, or after horizon_days.
    """
    p = SimulationParams(**cfg["simulation"])
    h = cfg["horizon_days"]
    test = df[df["split"] == "test"].sort_values(["Date", "Ticker"])
    dates = list(pd.Series(test["Date"].unique()).sort_values())
    by_date = {d: g.set_index("Ticker") for d, g in test.groupby("Date")}

    cash = p.initial_capital
    holdings = {}          # ticker -> dict(entry_price, shares, age)
    equity_curve = []
    for i, d in enumerate(dates):
        today = by_date[d]
        # 1) Sell: stop-loss, take-profit, or held long enough.
        for tkr in list(holdings):
            if tkr not in today.index:
                continue
            pos, price = holdings[tkr], float(today.loc[tkr, "Close"])
            low, high = float(today.loc[tkr, "Low"]), float(today.loc[tkr, "High"])
            pos["age"] += 1
            sell = None
            if low <= pos["entry_price"] * p.stop_loss:
                sell = pos["entry_price"] * p.stop_loss      # stop-loss hit
            elif high >= pos["entry_price"] * p.take_profit:
                sell = pos["entry_price"] * p.take_profit    # take-profit hit
            elif pos["age"] >= h:
                sell = price                                 # time's up
            if sell is not None:
                cash += pos["shares"] * sell * (1 - p.fees / 2)   # sell, pay half the fee
                del holdings[tkr]
        # 2) Buy: yesterday's top_k signals, if today's low reaches our cheaper price.
        if 0 < i < len(dates) - 1:
            prev = by_date[dates[i - 1]]
            picks = prev[(prev["buy"] == 1)].sort_values("proba", ascending=False)
            picks = picks[~picks.index.isin(holdings)].head(p.top_k)
            free_slots = p.top_k - len(holdings)
            for tkr in list(picks.index)[:max(0, free_slots)]:
                if tkr not in today.index or free_slots <= 0:
                    continue
                prev_close = float(prev.loc[tkr, "Close"])
                limit = prev_close * p.lower_entry
                if float(today.loc[tkr, "Low"]) <= limit:        # order fills only if price dips
                    spend = cash / max(1, free_slots)
                    shares = spend / limit * (1 - p.fees / 2)    # buy, pay half the fee
                    cash -= spend
                    holdings[tkr] = {"entry_price": limit, "shares": shares, "age": 0}
                    free_slots -= 1
        value = cash + sum(h2["shares"] * float(today.loc[t, "Close"])
                           for t, h2 in holdings.items() if t in today.index)
        equity_curve.append({"Date": d, "equity": value, "cash": cash, "positions": len(holdings)})

    daily = pd.DataFrame(equity_curve)
    years = max(1e-9, (daily["Date"].max() - daily["Date"].min()).days / 365.25)
    final = float(daily["equity"].iloc[-1])
    return {"daily": daily, "final_equity": final,
            "cagr": cagr(p.initial_capital, final, years), "years": years}
