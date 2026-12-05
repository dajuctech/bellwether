"""STEP 5 - Write the results.

Saves a readable results.md plus a few CSVs. The benchmark is the S&P 500's
published long-run CAGR (not a downloaded index).
"""
from __future__ import annotations
import pandas as pd
from sklearn.metrics import precision_score
from .features import feature_columns, TARGET
from .utils import ROOT, get_logger

log = get_logger()

# Benchmark: the S&P 500's published long-run CAGR.
SP500_CAGR_30Y = 0.112
SP500_CAGR_5Y = 0.132


def write_reports(cfg: dict, df: pd.DataFrame, trained: dict, basic: pd.DataFrame, portfolio: dict) -> None:
    folder = ROOT / cfg["paths"]["reports"]
    folder.mkdir(parents=True, exist_ok=True)
    test = df[(df["split"] == "test") & df["growth_future_30d"].notna()]
    base_rate = float(test[TARGET].mean())

    # Precision per model vs the "always buy" base rate.
    scores = []
    for name in trained["models"]:
        buy = test[f"buy_{name}"] == 1
        prec = float(precision_score(test[TARGET], buy, zero_division=0)) if buy.any() else 0.0
        scores.append({"model": name, "test_precision": round(prec, 4),
                       "buy_signals": int(buy.sum()), "always_buy_base_rate": round(base_rate, 4)})
    pd.DataFrame(scores).to_csv(folder / "model_scores.csv", index=False)
    pd.DataFrame(trained["trials"]).to_csv(folder / "validation_trials.csv", index=False)
    basic.to_csv(folder / "basic_simulations.csv", index=False)
    portfolio["daily"].to_csv(folder / "portfolio_daily.csv", index=False)
    latest = df[df["Date"] == df["Date"].max()].sort_values("proba", ascending=False)
    latest[["Date", "Ticker", "proba", "buy"]].to_csv(folder / "latest_signals.csv", index=False)

    def pct(x): return f"{x:.1%}"
    lines = [
        "# Results", "",
        "> Educational backtest only — not investment advice.", "",
        f"Universe: {df['Ticker'].nunique()} US stocks. Rows: {len(df):,}. "
        f"Test period: {test['Date'].min().date()} to {test['Date'].max().date()}.", "",
        "## 1. Model precision (when it says BUY, how often it was right)", "",
        "| Model | Test precision | Buy signals | 'Always buy' base rate |",
        "|---|---:|---:|---:|",
    ]
    for s in scores:
        lines.append(f"| {s['model']} | {pct(s['test_precision'])} | {s['buy_signals']} | {pct(s['always_buy_base_rate'])} |")
    lines += [
        "", "A score above the base rate means the model beats 'always buy'.", "",
        "## 2. Basic simulation — $100 per buy signal", "",
        "| Model | Trades | Net $ | Capital $ | CAGR |", "|---|---:|---:|---:|---:|",
    ]
    for _, r in basic.iterrows():
        lines.append(f"| {r['strategy']} | {int(r['trades'])} | {r['net']:.0f} | {int(r['capital']):,} | {pct(r['cagr'])} |")
    lines += [
        "", "## 3. Advanced simulation — a reinvesting $10,000 portfolio", "",
        f"- Final value: ${portfolio['final_equity']:,.0f} over {portfolio['years']:.1f} years",
        f"- **CAGR: {pct(portfolio['cagr'])}**", "",
        "## 4. Benchmark", "",
        f"- S&P 500 published CAGR: **{pct(SP500_CAGR_30Y)}** (30-year), **{pct(SP500_CAGR_5Y)}** (last 5-year).",
        f"- Our advanced strategy: **{pct(portfolio['cagr'])}**.",
        "- Beating a simple buy-and-hold of the S&P 500 is genuinely hard.", "",
        "## 5. Your own write-up (fill this in)", "",
        "Explain why you chose these stocks and horizon, look at where the model was wrong",
        "(eda.ipynb), and say what the numbers mean. The code can't write your conclusions.",
    ]
    (folder / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("STEP 5: wrote reports/results.md and CSVs")
