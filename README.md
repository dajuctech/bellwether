# Bellwether

**Machine-learning trading signals and strategy backtesting for US equities.**

Bellwether downloads daily prices and macroeconomic data, engineers features, and trains tuned tree-based models to estimate the probability that a stock rises over the next 30 trading days. It turns those probabilities into buy/skip signals and backtests two trading strategies against a buy-and-hold S&P 500 benchmark — reproducibly, from a single command.

> ⚠️ **Not investment advice.** Bellwether is a research and educational backtest. It simulates trades on historical data; it does not place real orders. Past performance does not predict future results, and beating a simple buy-and-hold of the S&P 500 is genuinely hard.

## Highlights

- **One combined dataset** — prices (yfinance) + macro series (FRED), merged to one row per (date, ticker) with no look-ahead.
- **Leak-free features and targets** — growth ratios, moving averages, volatility, and calendar/ticker dummies; any "future" column is only ever the prediction target.
- **Tuned models** — Decision Tree and Random Forest, with tree depth selected on a time-ordered validation split and scored by precision.
- **Two backtests** — a flat $100-per-signal simulation and a reinvesting portfolio with position sizing, stop-loss, take-profit, and limit entries.
- **Reproducible** — deterministic runs, cached data, locked dependencies (`uv`), and a single entry point.

## Pipeline

| Stage | Module | What it does |
|---|---|---|
| Data | `scripts/data_sources.py` | Download and cache daily prices (yfinance) and macro series (FRED) |
| Build table | `scripts/build_dataframe.py` | Merge into one row per (Date, Ticker); attach macro as last-known values |
| Features | `scripts/features.py` | Growth ratios, SMA10/20, volatility, log-volume, dummies, and the 30-day target |
| Model | `scripts/model.py` | Time-ordered split; tune Decision Tree / Random Forest depth by precision |
| Predict | `scripts/predict.py` | Convert probabilities into buy/skip signals and daily ranks |
| Backtest | `scripts/simulate.py` | Flat-stake and reinvesting-portfolio simulations, net of fees |
| Report | `scripts/report.py` | Write `results.md` and CSVs; compare CAGR to the S&P 500 |
| Orchestrate | `main.py` | Run the whole pipeline end to end |

## Quickstart

Requires **Python 3.11+** and **[uv](https://docs.astral.sh/uv/)**.

```bash
uv sync
uv run python main.py
```

`uv sync` creates an isolated environment from `pyproject.toml` / `uv.lock`; `uv run python main.py` executes the full pipeline. It uses the cached data in `local_data/` by default. To pull fresh data, set `use_cache: false` in `config.yaml` and run again.

## Output

All results are written to `reports/`:

| File | Contents |
|---|---|
| `results.md` | Human-readable summary: precision, both backtests, and the S&P benchmark |
| `model_scores.csv` | Test precision and signal counts vs the "always-buy" base rate |
| `validation_trials.csv` | Depth-tuning results |
| `basic_simulations.csv` | Flat $100-per-signal: trades, net P&L, capital, CAGR |
| `portfolio_daily.csv` | Reinvesting-portfolio equity curve |
| `latest_signals.csv` | The most recent day's ranked signals |

## Configuration

Everything is driven by `config.yaml` — no code changes required: the `universe` (tickers), `horizon_days`, the train/validation/test split, the model choice and `depth_grid`, the buy `threshold`, the simulation parameters (`top_k`, `stop_loss`, `take_profit`, `lower_entry`), and `use_cache`.

## Project layout

```
bellwether/
├── main.py                  end-to-end pipeline (one command)
├── config.yaml              all settings
├── pyproject.toml / uv.lock dependencies (managed with uv)
├── scripts/                 one module per pipeline stage
├── notebooks/               eda.ipynb (analysis) + system_test.ipynb (full run)
├── dashboard/app.py         optional Streamlit data explorer
├── reports/                 generated results
├── models/                  saved trained model
└── local_data/              cached data (git-ignored)
```

## Notebooks

- `notebooks/eda.ipynb` — target balance, feature/target correlations, and per-ticker error analysis.
- `notebooks/system_test.ipynb` — runs the entire pipeline and displays precision, both backtests, and the latest signals.

Open either in VS Code or Jupyter and select the project's `.venv` interpreter.

## Optional: dashboard

```bash
uv sync --extra dashboard
uv run streamlit run dashboard/app.py
```

A Streamlit page for exploring the downloaded prices and macro series. Add `--server.address localhost` to keep it local.

## Methodology and guardrails

- **No look-ahead / data leakage.** Any column describing the future is a prediction target, never a feature. Macro values are joined as last-known observations and forward-filled within each ticker only.
- **Time-ordered evaluation.** Rows are split by date (never shuffled); depth is tuned on validation, and the test set is untouched until the final score.
- **Honest benchmark.** Strategy CAGR is compared to the S&P 500's published long-run return. The bar is precision above the base rate and CAGR above the benchmark — not raw accuracy.
- **No data in version control.** `local_data/` and `models/` are git-ignored; recreate them by running the pipeline.

## Background

Bellwether is the capstone project for the DataTalks.Club Stock Markets Analytics Zoomcamp. For a guided, build-from-scratch walkthrough see [`step-by-step-process.md`](step-by-step-process.md); the full project plan and grading map is in [`../prd.md`](../prd.md).
