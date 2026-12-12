# Bellwether: Run and Understand the Project Step by Step

This walkthrough explains how to run the existing Bellwether project and follow the course ideas through its code. Work through one step at a time. Run the short check at the end of a step before moving on.

The project follows this course workflow:

```text
Get prices and economic data
    → Combine the sources into one table
    → Create features and future answers
    → Train and compare models
    → Turn predictions into signals
    → Simulate trades and count the money
    → Save results and repeat the workflow
```

**Checked on 12 December 2026** against the local lecture notebooks, the five module notes, the current Python files, and the [official project requirements](https://github.com/DataTalksClub/stock-markets-analytics-zoomcamp/blob/main/projects/README.md).

The explanations below use the project's existing sources, features, models, and trading rules. The course contains more experiments than this particular project implements. Step 19 identifies those differences so you can see exactly what is covered.

For the wider course explanations, use the [complete beginner's guide](../course-project-review.md). This file concentrates on executing and understanding Bellwether.

## How to use this walkthrough

If this is your first run, complete **Steps 1–7**. That gives you a working environment and generated outputs.

Next, use **Step 8** to open the existing system notebook. **Steps 9–16** explain the stages and provide small inspection cells you can run in that notebook.

Finish with **Steps 17–22** to explore the data, understand the existing automation, check course coverage, and prepare your findings.

The Python inspection cells share the variables introduced in Step 8. Run them in order within the same notebook session. They inspect the existing workflow rather than implement another model or strategy.

To implement the project yourself, start with [Build the project file by file](#build-the-project-file-by-file). It gives the folder structure, settings, dependencies, shared helpers, and file creation order. The complete pipeline files appear beside their explanations in Steps 9–18, and the build section includes every code cell for both project notebooks.

A block labelled **Complete file** belongs in the named file in your editor. It includes the imports and supporting definitions. A block labelled **reading excerpt** explains part of an already supplied file. A notebook **inspection cell** examines objects returned by the pipeline; it is not a replacement for a source file.

These complete blocks reproduce the current project. The known target, timing, execution, and benchmark limitations discussed below remain relevant to that code.

## Step 1 — Understand the question and the basic words

Bellwether studies ten large US companies. Its model question is:

> Using the information attached to a stock's completed trading session, will its closing price be higher 30 trading observations later?

The strategy question is:

> What happens to hypothetical money when we use those predictions under the project's entry, exit, fee, and position rules?

These are separate questions. A correct direction prediction does not automatically produce a profitable trade.

| Word | Plain meaning |
|---|---|
| Ticker | A company's market symbol, such as AAPL |
| Trading session | A day when the relevant exchange trades |
| DataFrame | A table of rows and columns in pandas |
| Feature | An input used to make a prediction |
| Target or label | The later answer the model learns to predict |
| Horizon | How far ahead that answer is measured |
| Model | A rule learned from examples |
| Signal | A decision produced by the rule, such as a buy candidate |
| Backtest | Applying a declared strategy to historical data |
| Position | Shares currently held |
| Cash | Money currently available to spend |
| Equity | Cash plus the current value of held investments |

A daily stock row contains **OHLCV**: Open, High, Low, Close, and Volume. Open and Close describe the session's beginning and ending prices; High and Low describe its extremes. Volume counts shares traded.

The key `Date, Ticker` identifies a company on one date. For this project, it should identify one row uniquely.

The five course modules connect to the project as follows:

| Course module | What the project carries forward | Files to open |
|---|---|---|
| [1. Data sources](../01-intro-and-data-sources/note.md) | Daily stock history, FRED economic series, local source copies | [data_sources.py](scripts/data_sources.py) |
| [2. Working with data](../02-dataframe-analysis/note.md) | One combined table, lagged values, moving averages, dummies, targets | [build_dataframe.py](scripts/build_dataframe.py), [features.py](scripts/features.py) |
| [3. Modeling](../03-modeling/note.md) | Named inputs and answers, time periods, decision trees, precision | [model.py](scripts/model.py) |
| [4. Strategy simulation](../04-trading-strategy-and-simulation/note.md) | Random forest, probabilities, thresholds, fixed-size trades and costs | [predict.py](scripts/predict.py), [simulate.py](scripts/simulate.py) |
| [5. Advanced simulation and automation](../05-deployment-and-automation/note.md) | Cash, holdings, position limits, exits, reusable scripts | [simulate.py](scripts/simulate.py), [main.py](main.py), [system_test.ipynb](notebooks/system_test.ipynb) |

**Check your understanding:** explain why predicting a price increase and making money from a trade are different tasks.

## Step 2 — Open the correct folder in a terminal

A **terminal** is an application where you type commands. A **folder**, also called a directory, contains files.

On your Mac, open Terminal or the terminal panel in your editor. Type `cd ` followed by the path to your Bellwether folder. Wrap the path in quotation marks if it contains spaces:

```bash
cd "/path/to/bellwether"
```

`cd` changes the current folder. The quotation marks keep any spaces in the path together.

Replace `/path/to/bellwether` with the location of your own Bellwether folder on your computer.

Now run these commands separately:

```bash
pwd
ls
```

`pwd` prints the current folder. `ls` lists its visible contents.

You should be inside `bellwether` and see at least:

```text
config.yaml
main.py
notebooks
pyproject.toml
scripts
uv.lock
```

A **Python script** is a `.py` file. A **notebook** is an `.ipynb` file containing separate cells of text and code.

Commands labelled `bash` in this guide belong in the terminal. Blocks labelled `python` belong in a Python or notebook session, as stated beside them. Do not type the Markdown fence marks themselves.

**Checkpoint:** do not continue until `main.py` and `config.yaml` are in the folder printed by `pwd`.

## Step 3 — Prepare the project's Python environment

A **library**, also called a package, is reusable code. This project uses pandas for tables, scikit-learn for models, and other libraries listed in [pyproject.toml](pyproject.toml).

A **virtual environment** keeps this project's installed libraries together. Its folder is `.venv`.

The project already uses **uv** to create that environment and run Python.

### Check whether uv is available

Run in the terminal:

```bash
uv --version
```

You should see a version number.

If the terminal says `command not found`, follow the [official uv installation instructions](https://docs.astral.sh/uv/getting-started/installation/) for macOS. Reopen the terminal if the installer asks you to, return to the Bellwether folder, and repeat the version check.

### Install the declared dependencies

From the Bellwether folder, run:

```bash
uv sync --locked
```

The first installation may need internet access.

`pyproject.toml` declares the dependencies. `uv.lock` records resolved versions. `--locked` checks that the lock file matches the project rather than silently changing it. See the [uv locking and syncing documentation](https://docs.astral.sh/uv/concepts/projects/sync/).

The project requires Python 3.11 or later. Check the interpreter that uv actually selected:

```bash
uv run --frozen python --version
```

The Python used by an unrelated system command can be different from the project's Python.

Now check the core imports:

```bash
uv run --frozen python -c "import pandas, numpy, sklearn, yfinance, pandas_datareader, yaml, pyarrow; print('Project imports work')"
```

Expected final output:

```text
Project imports work
```

`-c` asks Python to execute the short string that follows it. `import` loads a library.

For the remaining terminal commands, use `uv run --frozen`. This uses the project's environment without updating the lock file. You do not need to activate `.venv` manually.

You do not need to run `uv init`, create another environment, install all packages separately with pip, or regenerate the lock file to execute this existing project.

**Checkpoint:** the version is compatible and the import check succeeds.

## Step 4 — Read the current settings before running

Open [config.yaml](config.yaml) in your editor. **YAML** is the readable settings format used here. Indentation groups related settings, so preserve it when editing.

For the first run, keep the existing values.

| Setting | Current value | Meaning |
|---|---|---|
| project_name | bellwether | Project label |
| vertical | Ten large US companies | Description used in the log |
| universe | MSFT, AAPL, GOOG, NVDA, AMZN, META, JPM, LLY, V, AVGO | Companies requested when prices are downloaded |
| start_date | 2000-01-01 | Earliest retained price date; also passed to macro requests |
| horizon_days | 30 | Number of later ticker observations used for the target |
| train_prop / val_prop / test_prop | 0.70 / 0.15 / 0.15 | Proportions of unique dates assigned to the three periods |
| model | random_forest | Model whose signals drive the portfolio |
| depth_grid | [4, 7, 10] | Candidate tree depths |
| rf_n_estimators | 100 | Trees in the random forest |
| threshold | 0.55 | Cutoff applied to the estimated positive probability |
| use_cache | true | Reuse raw source files when they exist |

Both model types are trained. The `model` setting selects which one's signals are copied into the shared `proba` and `buy` columns.

The portfolio settings are:

```yaml
simulation:
  initial_capital: 10000
  fees: 0.002
  top_k: 5
  stop_loss: 0.80
  take_profit: 1.15
  lower_entry: 0.99
```

In the actual simulation code, `top_k` limits simultaneous holdings. The configuration comment saying “per day” does not fully describe that behaviour.

The path settings point to `local_data/`, `models/`, and `reports/` inside the project.

Keep `horizon_days: 30` while learning this version. Although the calculation reads that setting, target column names still contain `30d`. Changing the setting alone leaves misleading names.

**Checkpoint:** identify the company list, target horizon, selected model, and starting capital without looking at this explanation.

## Step 5 — Understand cached and fresh data

A **cache** is a saved local copy. The project caches raw data under `local_data/`:

```text
prices.parquet
fred_GDPPOT.parquet
fred_CPILFESL.parquet
fred_FEDFUNDS.parquet
fred_DGS1.parquet
fred_DGS5.parquet
fred_DGS10.parquet
```

**Parquet** is a compact table-storage format. Read it with pandas rather than treating it as a text file.

With `use_cache: true`:

- An existing cache file is read.
- A missing cache file still triggers a download.
- Features, model fitting, predictions, and simulations are recalculated.

With `use_cache: false`, the source data is requested again and the raw cache files are overwritten. This needs internet access.

For your first run, leave caching enabled. It makes the experiment easier to follow when the saved files are available.

A cached run is not automatically current. The cache checked for this walkthrough ended on **4 December 2026**, even though the walkthrough was checked on 12 December.

Also, changing `universe` does not automatically replace an existing `prices.parquet`. Verify which tickers the cache contains before assuming the new list was used.

There are no `--demo` or `--refresh` command-line options in the current `main.py`. Freshness is controlled through `config.yaml`.

**Checkpoint:** explain why `use_cache: true` can still need the internet on another learner's first run.

## Step 6 — Run the complete project

From the Bellwether folder, run in the terminal:

```bash
uv run --frozen python main.py
```

This executes the functions already written in the project. You do not have to run each script separately.

It can download missing data, trains both model types, calculates both simulations, and writes results. Generated report files and the saved model are overwritten on another full run.

A **log** is the sequence of messages describing progress. Typical messages include:

```text
STEP 1a: loading cached prices (prices.parquet)
STEP 1b: have 6 macro series
STEP 2a: combined table has ... rows and ... columns
STEP 2b: built ... features and the 30-day target
STEP 3a: split by date -> train/validation/test
STEP 3b: decision_tree best depth=...
STEP 3b: random_forest best depth=...
STEP 5: wrote reports/results.md and CSVs
Latest session ... - candidate BUY signals (not orders): ...
=== DONE. Read reports/results.md ===
```

Timestamps and numbers depend on the run. The absence of separate Step 4 log messages does not mean those functions were skipped.

The terminal prints at most `top_k` latest positive candidates. If none pass the threshold, it can report zero candidates without printing a candidate table. That is a valid outcome.

These are simulated research signals. The script does not submit broker orders.

### Check that outputs were written

Run:

```bash
ls reports
ls models
```

You should find the files explained in Step 7 and `models/model.pkl`.

Completing execution means the pipeline ran. It does not establish that its data timing, trading assumptions, or performance claims are all valid. The relevant limitations are explained at the stage where they arise below.

## Step 7 — Open the results and understand each file

Start with `reports/results.md`. Then inspect its supporting CSVs. A **CSV** is a text table whose columns are separated by commas.

| File | What it contains | First question to ask |
|---|---|---|
| reports/model_scores.csv | Test precision, selected-call count, and baseline share for each model | Which rows were eligible to score? |
| reports/validation_trials.csv | Candidate depths, validation precision, and validation-call counts | Which setting was selected before test evaluation? |
| reports/basic_simulations.csv | Fixed-size trade sums, fees, approximate capital, and CAGR | Is the capital figure an estimate? |
| reports/portfolio_daily.csv | Date, equity, cash, and position count | What happened to account value over time? |
| reports/latest_signals.csv | Latest date's tickers, probabilities, and threshold decisions | Is the source date recent and complete? |
| reports/results.md | Generated summary and a write-up placeholder | Which statements need your own interpretation? |
| models/model.pkl | The selected fitted estimator | Is the rest of the experiment documented too? |

**Precision** is the fraction of positive predictions that were correct. If 7 of 10 selected predictions were up, precision is 70%.

The **always-buy baseline** is the positive-target share among the same eligible rows. It provides a simple comparison. Beating that percentage on one dataset does not by itself prove a profitable or durable strategy.

**CAGR**, compound annual growth rate, expresses growth as an equivalent yearly compound rate:

```text
CAGR = (final equity / initial equity)^(1 / elapsed years) − 1
```

For example, 10,000 growing to 12,100 over exactly two years gives 10% CAGR.

To inspect a CSV directly from the terminal:

```bash
uv run --frozen python -c "import pandas as pd; print(pd.read_csv('reports/model_scores.csv').to_string(index=False))"
```

To inspect the source date and latest signals:

```bash
uv run --frozen python -c "import pandas as pd; print(pd.read_csv('reports/latest_signals.csv').to_string(index=False))"
```

The CSV can contain every latest-date company, including `buy=0`. The terminal's shorter candidate list contains positive calls only.

### Keep your own findings where another run will preserve them

The pipeline rewrites `reports/results.md`, including its write-up placeholder. Put your maintained findings in the project's `README.md`, or preserve a separate copy of a generated report before editing it.

The project does not save a complete transformed table, full historical prediction export, feature-order bundle, or trade-by-trade ledger. It saves the specific outputs listed above.

**Checkpoint:** find one probability, one precision, and one portfolio equity value, and explain why they measure different things.

## Step 8 — Open the existing system notebook

A notebook **kernel** is the Python process that executes its cells. It needs to use the same environment as the project.

In VS Code:

1. Open the Bellwether folder.
2. Open [notebooks/system_test.ipynb](notebooks/system_test.ipynb).
3. Use the notebook's kernel selector and choose the project's `.venv/bin/python`.
4. Run the cells from top to bottom.

If notebook support is missing from your editor, enable its Python and Jupyter notebook support. The project's dependency installation already includes `ipykernel`, which supplies the Python kernel. A JupyterLab application is not included in the project dependencies, so `uv run jupyter lab` is not a guaranteed working command for this environment.

### Make sure the notebook is working from the expected folder

The existing notebooks use paths such as `../config.yaml` and `../reports/model_scores.csv`. Those paths assume that the notebook's current working folder is `bellwether/notebooks`.

If needed, add a cell before the existing code and run:

<!-- walkthrough-python: notebook-folder -->
```python
from pathlib import Path
import os

# Some editors start a notebook in the project root.
if Path("main.py").is_file() and Path("notebooks").is_dir():
    os.chdir("notebooks")

print("Notebook working folder:", Path.cwd())
assert Path("../main.py").is_file()
assert Path("../config.yaml").is_file()
```

Expected: the printed path ends in `bellwether/notebooks`, and both checks pass. This changes the working folder of the kernel; typing `cd` in a separate terminal does not change an already running kernel.

The first existing code cell contains:

```python
import sys; sys.path.append('..')
import pandas as pd, matplotlib.pyplot as plt
from main import run

out = run()
print('keys:', list(out))
```

Run that cell once. It runs the entire pipeline again, including training and report writing.

`sys.path.append('..')` allows imports from the parent project folder. `out` is a **dictionary**, a collection accessed by named keys.

Its keys are:

```text
df
trained
basic
portfolio
```

- `out["df"]` contains the combined table, features, split labels, and predictions.
- `out["trained"]` contains both estimators, the selected model name, validation trials, and the feature list.
- `out["basic"]` contains the fixed-size simulation results.
- `out["portfolio"]` contains the daily account table, final equity, CAGR, and elapsed years.

For the inspection cells in Steps 9–16, add a cell after that first pipeline cell and run:

<!-- walkthrough-python: inspection-setup -->
```python
from scripts.utils import load_config
from scripts.features import feature_columns

cfg = load_config()
df = out["df"]
trained = out["trained"]

print("Rows and columns:", df.shape)
print("Selected model:", trained["selected"])
print("Number of model inputs:", len(trained["features"]))
```

The terminal run and notebook run call the same workflow. The notebook lets you retain its returned objects and inspect them.

**Checkpoint:** explain what `out["df"]` contains and why you must run the setup before later inspection cells.

## Step 9 — Follow the data stage from Module 1

Open [scripts/data_sources.py](scripts/data_sources.py). Its main entry is `get_data(cfg)`.

A **function** is a named group of instructions. Here `cfg` is the settings dictionary loaded from `config.yaml`.

This function returns two kinds of tables:

```text
data["prices"] → price histories stacked across tickers
data["macro"]  → a dictionary of economic-series tables
```

**Complete file: `scripts/data_sources.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/data_sources.py -->
```python
"""STEP 1 - Get the data.

Download daily stock prices (yfinance) and economy numbers (FRED), and cache them
to local_data/ so we don't download every time.
"""
from __future__ import annotations
import time
import pandas as pd
from .utils import data_path, get_logger

log = get_logger()

# The FRED economy series we pull.
FRED_SERIES = ["GDPPOT", "CPILFESL", "FEDFUNDS", "DGS1", "DGS5", "DGS10"]


def download_prices(cfg: dict) -> pd.DataFrame:
    """One table of daily prices for every ticker in cfg['universe']."""
    cache = data_path(cfg, "prices.parquet")
    if cfg.get("use_cache") and cache.exists():
        log.info("STEP 1a: loading cached prices (%s)", cache.name)
        return pd.read_parquet(cache)

    import yfinance as yf
    frames = []
    for ticker in cfg["universe"]:
        log.info("  downloading %s ...", ticker)
        hist = yf.Ticker(ticker).history(period="max", interval="1d")
        if hist is None or hist.empty:
            raise RuntimeError(f"No prices for {ticker}. Check the symbol or your internet.")
        hist = hist.reset_index()
        hist["Ticker"] = ticker
        frames.append(hist)
        time.sleep(0.5)                                                  # be polite to the free API
    prices = pd.concat(frames, ignore_index=True)
    # Make every date a plain date with no time zone, so later merges line up.
    prices["Date"] = pd.to_datetime(prices["Date"], utc=True).dt.tz_localize(None).dt.normalize()
    prices.to_parquet(cache, index=False)
    log.info("STEP 1a: saved %d price rows for %d tickers", len(prices), prices.Ticker.nunique())
    return prices


def _fred_one(series_id: str, start: str) -> pd.DataFrame:
    """Download one FRED series (with a no-key CSV backup if the library fails)."""
    try:
        from pandas_datareader import data as pdr
        out = pdr.DataReader(series_id, "fred", start=start)
        out.index.name = "Date"
        return out
    except Exception as err:
        log.warning("  FRED reader failed for %s (%s) - using the CSV backup", series_id, err)
        out = pd.read_csv(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}")
        out.columns = ["Date", series_id]
        out["Date"] = pd.to_datetime(out["Date"], errors="coerce")
        out[series_id] = pd.to_numeric(out[series_id], errors="coerce")
        return out.dropna().set_index("Date").loc[start:]


def download_macro(cfg: dict) -> dict:
    """Download each FRED series and cache it. Returns {series_id: DataFrame}."""
    out = {}
    for series_id in FRED_SERIES:
        cache = data_path(cfg, f"fred_{series_id}.parquet")
        if cfg.get("use_cache") and cache.exists():
            out[series_id] = pd.read_parquet(cache)
            continue
        log.info("  downloading FRED %s ...", series_id)
        series = _fred_one(series_id, cfg["start_date"])
        series.to_parquet(cache)
        out[series_id] = series
    log.info("STEP 1b: have %d macro series", len(out))
    return out


def get_data(cfg: dict) -> dict:
    """Run both downloads (or load the cached copies when use_cache is true)."""
    return {"prices": download_prices(cfg), "macro": download_macro(cfg)}
```

### Prices from yfinance

For each configured ticker, the downloader calls:

```python
yf.Ticker(ticker).history(period="max", interval="1d")
```

This is a line to recognise in the source file, not a standalone inspection cell: `yf` and `ticker` are defined inside that source workflow.

`period="max"` requests the available history. `interval="1d"` requests daily rows. The price downloader does not restrict this request to `start_date`; the later table-building stage filters retained prices.

The code resets the date index into a column, attaches the ticker, stacks the companies, normalises dates, and saves `prices.parquet`.

The downloader currently relies on the library's adjustment defaults. Adjusted historical prices can incorporate splits and dividends. Do not assume those values are literal historical execution prices or add the same dividend adjustment again. [Module 1](../01-intro-and-data-sources/note.md) explains that distinction.

If a ticker returns no rows, the downloader raises an error. It does not silently replace that stock with another source.

### Economic series from FRED

FRED is the Federal Reserve Bank of St. Louis's economic-data service.

| Source ID | Plain meaning |
|---|---|
| GDPPOT | Estimated real potential economic output |
| CPILFESL | Core consumer-price index, excluding food and energy |
| FEDFUNDS | Monthly average effective federal funds rate |
| DGS1 | One-year Treasury yield |
| DGS5 | Five-year Treasury yield |
| DGS10 | Ten-year Treasury yield |

Potential output is an estimate of capacity, not the same as actual measured GDP. A CPI index level is not itself an inflation percentage.

A FRED request normally uses `pandas_datareader`. If that request raises an exception, the code tries FRED's public CSV route. That is another route to the same economic source; it is not a stock-price fallback.

### Inspect the cached prices

Run this cell in the system notebook after Step 8:

<!-- walkthrough-python: inspect-prices -->
```python
raw_prices = pd.read_parquet("../local_data/prices.parquet")

print(raw_prices[["Date", "Ticker", "Open", "High", "Low", "Close", "Volume"]].head())
print("Cached companies:", sorted(raw_prices["Ticker"].unique()))
print("Cached last date:", raw_prices["Date"].max())
```

Compare the company list with `cfg["universe"]`. If the cache was made under older settings, those lists may differ.

**Checkpoint:** explain where each source is saved and why cached data can be older than the day you run the program.

## Step 10 — Follow the combined-table stage from Module 2

Open [scripts/build_dataframe.py](scripts/build_dataframe.py). Its main function is `build_combined(cfg, data)`.

It creates one daily company table by:

1. Keeping prices from `start_date` onwards.
2. Creating month and quarter keys from each price date.
3. Deriving four economic growth columns.
4. Joining quarterly data by quarter, monthly data by month, and daily yields by date.
5. Sorting by ticker and date.
6. Forward-filling economic gaps within each ticker.

**Complete file: `scripts/build_dataframe.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/build_dataframe.py -->
```python
"""STEP 2a - Build ONE table.

Combine prices + economy data into a single table: one row per (Date, Ticker),
keeping 2000 onward. Macro values are attached using the last-known value so we
never peek into the future.
"""
from __future__ import annotations
import pandas as pd
from .utils import get_logger

log = get_logger()

# The macro feature columns we end up with.
MACRO = ["gdppot_us_yoy", "gdppot_us_qoq", "cpi_core_yoy", "cpi_core_mom",
         "FEDFUNDS", "DGS1", "DGS5", "DGS10"]


def _prep_macro(macro: dict) -> dict:
    """Turn raw FRED series into year-over-year / period-over-period growth columns."""
    g = macro["GDPPOT"].copy()                       # quarterly
    g["gdppot_us_yoy"] = g["GDPPOT"] / g["GDPPOT"].shift(4) - 1
    g["gdppot_us_qoq"] = g["GDPPOT"] / g["GDPPOT"].shift(1) - 1

    c = macro["CPILFESL"].copy()                      # monthly
    c["cpi_core_yoy"] = c["CPILFESL"] / c["CPILFESL"].shift(12) - 1
    c["cpi_core_mom"] = c["CPILFESL"] / c["CPILFESL"].shift(1) - 1

    return {
        "quarter": g[["gdppot_us_yoy", "gdppot_us_qoq"]],
        "month": c[["cpi_core_yoy", "cpi_core_mom"]].join(macro["FEDFUNDS"][["FEDFUNDS"]], how="outer"),
        "day": macro["DGS1"][["DGS1"]].join(macro["DGS5"][["DGS5"]], how="outer").join(macro["DGS10"][["DGS10"]], how="outer"),
    }


def build_combined(cfg: dict, data: dict) -> pd.DataFrame:
    df = data["prices"].copy()
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None).dt.normalize()
    df = df[df["Date"] >= cfg["start_date"]].copy()
    df["ticker_type"] = "US"                           # all US tickers here

    # Keys for joining lower-frequency (monthly/quarterly) data.
    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df["Quarter"] = df["Date"].dt.to_period("Q").dt.to_timestamp()

    macro = _prep_macro(data["macro"])
    df = df.merge(macro["quarter"].reset_index().rename(columns={"Date": "Quarter", "DATE": "Quarter"}),
                  how="left", left_on="Quarter", right_on="Quarter")
    df = df.merge(macro["month"].reset_index().rename(columns={"Date": "Month", "DATE": "Month"}),
                  how="left", left_on="Month", right_on="Month")
    day = macro["day"].reset_index().rename(columns={"DATE": "Date"})
    day["Date"] = pd.to_datetime(day["Date"]).dt.normalize()
    df = df.merge(day, how="left", on="Date")

    # Fill macro gaps forward WITHIN each ticker (so one company never borrows another's value).
    df = df.sort_values(["Ticker", "Date"])
    df[MACRO] = df.groupby("Ticker")[MACRO].ffill()
    log.info("STEP 2a: combined table has %d rows and %d columns", len(df), df.shape[1])
    return df.reset_index(drop=True)
```

A **join**, or merge, attaches related columns using matching keys.

### Understand the economic transformations

The course calculates changes at the appropriate source frequency:

| Feature | Calculation |
|---|---|
| gdppot_us_yoy | Quarterly value / value four quarters earlier − 1 |
| gdppot_us_qoq | Quarterly value / previous quarter's value − 1 |
| cpi_core_yoy | Monthly index / index twelve months earlier − 1 |
| cpi_core_mom | Monthly index / previous month's index − 1 |

**YoY** means year over year, **QoQ** quarter over quarter, and **MoM** month over month.

For example, an index increasing from 200 to 210 has a change of `210 / 200 - 1 = 0.05`, or 5%.

These four derived columns, the federal funds rate, and the three Treasury yields make eight macro input columns.

### Understand forward fill without overstating it

**Forward fill** carries an earlier recorded value into a later empty cell.

Grouping by ticker prevents one company's recent row from filling another company's older row. That is useful.

However, the current joins use the period an observation describes, rather than the time it became public. A January statistic released in February must not be assumed available throughout January. Revised historical values also may differ from the values known then.

Therefore, this implementation does **not** establish that all macro inputs were available at each prediction time. The code comment saying it never looks ahead is too strong.

The revised module notes explain this problem. When interpreting the current run, keep it as a limitation of the implementation.

### Inspect the table's identity

The `df` returned by the full run already includes later stages too. We can still check its underlying row identity:

<!-- walkthrough-python: inspect-table -->
```python
print(df[["Date", "Ticker", "Close", "cpi_core_yoy", "DGS10"]].head())
print("Duplicate company/date keys:", df.duplicated(["Date", "Ticker"]).sum())
print(df.groupby("Ticker")["Date"].agg(["min", "max", "count"]))
```

Expected: zero duplicate company/date keys. Companies can have different history lengths because they did not all begin trading at the same time.

**Checkpoint:** explain the difference between a statistic's observation month and its publication date.

## Step 11 — Follow the features and targets from Module 2

Open [scripts/features.py](scripts/features.py). Its main function is `add_features(cfg, df)`.

A **lag** is an earlier observation aligned with the current row. A **rolling window** is a recent group of observations used for a calculation.

The function calculates price features separately within each ticker, in date order.

**Complete file: `scripts/features.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/features.py -->
```python
"""STEP 2b - Build the features and the target.

Past-only columns are FEATURES (what the model learns from). "Future" columns are
TARGETS (what we predict) and must NEVER be used as features (that would be leakage).
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .build_dataframe import MACRO
from .utils import get_logger

log = get_logger()

# Feature-set lists.
GROWTH = [f"growth_{n}d" for n in [1, 3, 7, 30, 90, 365]]
CUSTOM_NUMERICAL = ["SMA10", "SMA20", "growing_moving_average", "high_minus_low_relative",
                    "volatility", "ln_volume"]
NUMERICAL = GROWTH + CUSTOM_NUMERICAL + MACRO
TO_PREDICT = ["growth_future_30d", "is_positive_growth_30d_future"]
TARGET = "is_positive_growth_30d_future"
DUMMY_PREFIXES = ("Month_name_", "Weekday_", "Ticker_")


def feature_columns(df: pd.DataFrame) -> list[str]:
    """The model's inputs: the numerical features plus every dummy column.

    Built from the dataframe (not hard-coded) because dummy columns depend on
    which tickers/months are present. Never includes a 'future' target column.
    """
    numerical = [c for c in NUMERICAL if c in df.columns]
    dummies = [c for c in df.columns if c.startswith(DUMMY_PREFIXES)]
    return numerical + dummies


def add_features(cfg: dict, df: pd.DataFrame) -> pd.DataFrame:
    h = cfg["horizon_days"]
    out = []
    for _, g in df.groupby("Ticker", sort=True):
        g = g.sort_values("Date").copy()
        close, vol = g["Close"], g["Volume"]
        # Past growth: today's price vs n trading days ago.
        for n in [1, 3, 7, 30, 90, 365]:
            g[f"growth_{n}d"] = close / close.shift(n)
        # Custom features.
        g["SMA10"] = close.rolling(10).mean()
        g["SMA20"] = close.rolling(20).mean()
        g["growing_moving_average"] = np.where(g["SMA10"] > g["SMA20"], 1, 0)
        g["high_minus_low_relative"] = (g["High"] - g["Low"]) / close
        g["volatility"] = g["growth_1d"].rolling(30).std() * np.sqrt(252)
        g["ln_volume"] = np.log(vol.replace(0, np.nan)).fillna(0)
        # TARGETS: the FUTURE - only used as the answer, never as a feature.
        g["growth_future_30d"] = close.shift(-h) / close
        g["is_positive_growth_30d_future"] = np.where(g["growth_future_30d"] > 1, 1, 0)
        out.append(g)
    df = pd.concat(out, ignore_index=True)

    # Dummy variables: turn categories into 0/1 columns.
    df["Month_name"] = df["Date"].dt.month
    df["Weekday"] = df["Date"].dt.weekday
    dummies = pd.get_dummies(df[["Month_name", "Weekday", "Ticker"]].astype(str), dtype=int)
    df = pd.concat([df, dummies], axis=1)
    df = df.replace([np.inf, -np.inf], np.nan)
    log.info("STEP 2b: built %d features and the 30-day target", len(feature_columns(df)))
    return df
```

### Past-price features

| Group | Project columns | Meaning |
|---|---|---|
| Six growth factors | growth_1d, growth_3d, growth_7d, growth_30d, growth_90d, growth_365d | Current close / earlier close |
| Moving averages | SMA10, SMA20 | Mean of the latest 10 or 20 closes |
| Trend flag | growing_moving_average | 1 when SMA10 is above SMA20 |
| Relative range | high_minus_low_relative | (High − Low) / Close |
| Volatility | volatility | Rolling 30-observation standard deviation of daily growth, multiplied by √252 |
| Log-volume | ln_volume | Natural logarithm of share volume, with the code's zero/missing handling |

**SMA** means simple moving average. **Standard deviation** measures how spread out values are. The annualising factor uses a common assumption of about 252 trading sessions per year.

**Log-volume** compresses the scale of large volume numbers. The code replaces zero volume with missing before taking the logarithm, then fills the resulting missing value with zero. That is its chosen handling; zero should not be mistaken for an observed, valid logarithm of zero.

A 365-row stock lag is 365 trading observations, not one calendar year.

### Calendar and ticker indicators

The function turns month, weekday, and ticker categories into **dummy variables**, also called one-hot indicators.

For example, `Ticker_AAPL=1` identifies an Apple row; other ticker indicator columns are zero for that row.

The current complete cache produces:

```text
6 growth-factor columns
+ 6 other numerical price/volume columns
+ 8 macro columns
+ 12 month indicators
+ 5 weekday indicators
+ 10 ticker indicators
= 47 model inputs
```

The dummy count depends on which categories occur in the table. Forty-seven is a checked count for this dataset, not a universal requirement.

These are mostly course-derived inputs. The numerical total does not demonstrate the rubric's optional “20+ new features” criterion.

### Keep future answers separate

For the 30-session horizon:

```text
growth_future_30d = later close / current close
positive target = 1 if that factor is greater than 1
```

Consider an invented example:

```text
Close 30 observations ago: 180
Current close:            200
Close 30 observations later: 210

Past factor = 200 / 180 ≈ 1.1111
Future factor = 210 / 200 = 1.05
Future return = 1.05 − 1 = 5%
```

The past factor can be an input after the current session completes. The future factor is an answer used for later scoring.

The intended target is 1 for a known increase, 0 for a known non-increase, and missing when the future price is unavailable.

### Recognise a remaining target bug

The current code uses `np.where(future_growth > 1, 1, 0)`. A missing future growth compares as false, so the newest unknown answers become zero labels.

That does not mean those stocks actually fell. The report and basic simulation explicitly filter known future growth before outcome scoring, but the combined table still contains these incorrect zero labels.

On the checked ten-company cache, 300 future-growth values are unknown: the final 30 observations per company.

Run:

<!-- walkthrough-python: inspect-targets -->
```python
unknown = df["growth_future_30d"].isna()

print("Rows with an unknown future:", int(unknown.sum()))
print(df.loc[unknown, [
    "Date", "Ticker", "growth_future_30d", "is_positive_growth_30d_future"
]].tail())

inputs = feature_columns(df)
print("Number of inputs:", len(inputs))
assert set(inputs).isdisjoint({
    "growth_future_30d", "is_positive_growth_30d_future"
})
```

`assert` checks a condition and raises an error if it is false. Here it checks that answer columns are absent from the declared input list.

`feature_columns(df)` combines the named numerical list with recognised dummy prefixes. It is an explicit selection rule, not a general filter that removes every column whose name happens to contain “future.”

Excluding answer columns is essential. It does not resolve publication timing or all other leakage.

**Checkpoint:** calculate a growth factor and return, then explain why an unknown target must remain conceptually unknown even when the current code stores zero.

## Step 12 — Follow the time split from Module 3

Open `temporal_split` in [scripts/model.py](scripts/model.py).

**Complete file: `scripts/model.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/model.py -->
```python
"""STEP 3 - Train the model.

Split the dates in time order, clean the features, tune the tree depth on the
validation years, then train on train+validation and keep predictions for all rows.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_score
from .features import feature_columns, TARGET
from .utils import get_logger

log = get_logger()


def temporal_split(cfg: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Label each row train / validation / test BY DATE (never shuffle)."""
    out = df.sort_values(["Date", "Ticker"]).copy()
    dates = np.sort(out["Date"].unique())
    p = cfg["split"]
    v = dates[int(len(dates) * p["train_prop"])]
    t = dates[int(len(dates) * (p["train_prop"] + p["val_prop"]))]
    out["split"] = np.where(out["Date"] < v, "train", np.where(out["Date"] < t, "validation", "test"))
    log.info("STEP 3a: split by date -> train/validation/test")
    return out


def _clean(df: pd.DataFrame, feats: list[str]) -> pd.DataFrame:
    """Decision trees can't take inf/NaN, so replace them with 0."""
    return df[feats].replace([np.inf, -np.inf], np.nan).fillna(0)


def _make(kind: str, depth: int, cfg: dict):
    if kind == "decision_tree":
        return DecisionTreeClassifier(max_depth=depth, random_state=42)
    return RandomForestClassifier(max_depth=depth, n_estimators=cfg["rf_n_estimators"],
                                  random_state=42, n_jobs=-1)


def train_model(cfg: dict, df: pd.DataFrame) -> dict:
    feats = feature_columns(df)
    train = df[df["split"] == "train"]
    valid = df[df["split"] == "validation"]
    train_valid = df[df["split"].isin(["train", "validation"])]
    trials, models = [], {}
    for kind in ["decision_tree", "random_forest"]:
        # Tune depth on validation precision.
        best = None
        for depth in cfg["depth_grid"]:
            clf = _make(kind, depth, cfg).fit(_clean(train, feats), train[TARGET])
            buys = clf.predict_proba(_clean(valid, feats))[:, 1] >= cfg["threshold"]
            score = precision_score(valid[TARGET], buys, zero_division=0) if buys.any() else 0.0
            trials.append({"model": kind, "depth": depth, "validation_precision": round(float(score), 4),
                           "validation_buys": int(buys.sum())})
            if best is None or score > best[0]:
                best = (score, depth)
        # Retrain the best depth on train+validation.
        clf = _make(kind, best[1], cfg).fit(_clean(train_valid, feats), train_valid[TARGET])
        models[kind] = clf
        log.info("STEP 3b: %s best depth=%d (validation precision %.3f)", kind, best[1], best[0])
    return {"models": models, "selected": cfg["model"], "trials": trials, "features": feats}
```

It sorts the unique dates and assigns:

- The earliest 70% of dates to training.
- The next 15% to validation.
- The final 15% to test.

These are proportions of dates, not guaranteed proportions of rows. Company histories differ in length.

| Period | Job |
|---|---|
| Training | Learn candidate model rules |
| Validation | Choose the best candidate depth |
| Test | Evaluate the fixed model choice on later data |

Every company on the same date receives the same period label.

Run:

<!-- walkthrough-python: inspect-splits -->
```python
print(df.groupby("split")["Date"].agg(["min", "max", "nunique"]))
print(df["split"].value_counts())
```

The checked cache has these boundaries:

| Period | First date | Last date |
|---|---|---|
| Training | 3 January 2000 | 1 November 2018 |
| Validation | 2 November 2018 | 15 November 2022 |
| Test | 16 November 2022 | 4 December 2026 |

A fresh dataset can produce different boundaries.

### Understand what a date split does not fix

A training row near the end of training has a target measured 30 observations later. That answer can end inside validation. The same issue occurs before test.

The current split does not remove these overlapping answer windows. The revised [Module 3 note](../03-modeling/note.md) explains this limitation and the meaning of a target's end date.

Keep the implementation's date split distinct from a claim that the evaluation is completely free of future information.

**Checkpoint:** explain the different jobs of training, validation, and test without using the word “test” for all three.

## Step 13 — Follow training and tuning from Modules 3 and 4

Open `train_model` in [scripts/model.py](scripts/model.py).

The following is a reading excerpt from the complete `scripts/model.py` already shown in Step 12. Keep these functions in that same file; do not replace the whole file with this excerpt.

```python
def _clean(df: pd.DataFrame, feats: list[str]) -> pd.DataFrame:
    """Decision trees can't take inf/NaN, so replace them with 0."""
    return df[feats].replace([np.inf, -np.inf], np.nan).fillna(0)


def _make(kind: str, depth: int, cfg: dict):
    if kind == "decision_tree":
        return DecisionTreeClassifier(max_depth=depth, random_state=42)
    return RandomForestClassifier(max_depth=depth, n_estimators=cfg["rf_n_estimators"],
                                  random_state=42, n_jobs=-1)


def train_model(cfg: dict, df: pd.DataFrame) -> dict:
    feats = feature_columns(df)
    train = df[df["split"] == "train"]
    valid = df[df["split"] == "validation"]
    train_valid = df[df["split"].isin(["train", "validation"])]
    trials, models = [], {}
    for kind in ["decision_tree", "random_forest"]:
        # Tune depth on validation precision.
        best = None
        for depth in cfg["depth_grid"]:
            clf = _make(kind, depth, cfg).fit(_clean(train, feats), train[TARGET])
            buys = clf.predict_proba(_clean(valid, feats))[:, 1] >= cfg["threshold"]
            score = precision_score(valid[TARGET], buys, zero_division=0) if buys.any() else 0.0
            trials.append({"model": kind, "depth": depth, "validation_precision": round(float(score), 4),
                           "validation_buys": int(buys.sum())})
            if best is None or score > best[0]:
                best = (score, depth)
        # Retrain the best depth on train+validation.
        clf = _make(kind, best[1], cfg).fit(_clean(train_valid, feats), train_valid[TARGET])
        models[kind] = clf
        log.info("STEP 3b: %s best depth=%d (validation precision %.3f)", kind, best[1], best[0])
    return {"models": models, "selected": cfg["model"], "trials": trials, "features": feats}
```

A **Decision Tree** learns a sequence of feature questions that divides fitting examples into groups. Each final group provides an estimated class probability.

A **Random Forest** combines many trees built with random variation in fitting samples and feature choices. Here it contains 100 trees.

**max_depth** limits the depth of tree questions. A **hyperparameter** is a setting chosen around fitting, such as that depth.

The project follows this sequence for each model type:

1. Take the training rows.
2. Replace infinite input values with missing values and fill missing inputs with zero.
3. Fit a candidate at depth 4.
4. Predict validation probabilities.
5. Apply the configured threshold, 0.55.
6. Calculate validation precision and record the number of positive calls.
7. Repeat for depths 7 and 10.
8. Keep the depth with the highest validation precision.
9. Fit that chosen depth again on training plus validation.
10. Retain the fitted estimator for prediction.

If validation precision ties, the first candidate with that score remains selected. The candidate order therefore matters.

Both model types use a fixed random seed. Reusing the same inputs, settings, and environment supports repeatability; fresh or revised data can still change results.

### Understand input cleaning

A missing early moving average can occur because there is not enough history. An infinite ratio can arise from an invalid denominator.

This project's choice is to fill such input gaps with zero. Zero is not automatically a meaningful economic replacement. Also, support for missing values varies by estimator and library version, so the source comment saying trees universally cannot accept missing values is too broad.

That input handling is different from the unknown-target issue in Step 11.

### Read the actual tuning output

Run:

<!-- walkthrough-python: inspect-training -->
```python
print(pd.read_csv("../reports/validation_trials.csv").to_string(index=False))
print("Selected signal model:", trained["selected"])
print("Fitted model types:", list(trained["models"]))
```

On the checked cache, both models selected depth 7. The saved trial table shows the actual alternatives and their call counts.

Do not choose a depth by repeatedly checking which one produces the best final test result. Validation is the period assigned to that choice.

**Overfitting** means learning details that fail to carry over to later examples. A high fitting score alone is not evidence of generalisation.

**Checkpoint:** explain why the final refitted estimator has seen validation rows, and why those same rows are no longer an independent evaluation of that fitted estimator.

## Step 14 — Follow probabilities, thresholds, and ranking from Module 4

Open [scripts/predict.py](scripts/predict.py). Its function is `make_predictions(cfg, trained, df)`.

**Complete file: `scripts/predict.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/predict.py -->
```python
"""STEP 4a - Turn the model into buy/skip calls."""
from __future__ import annotations
from .model import _clean


def make_predictions(cfg: dict, trained: dict, df):
    out = df.copy()
    feats = trained["features"]
    for name, clf in trained["models"].items():
        out[f"proba_{name}"] = clf.predict_proba(_clean(out, feats))[:, 1]       # chance of going up
        out[f"buy_{name}"] = (out[f"proba_{name}"] >= cfg["threshold"]).astype(int)
    # The selected model's columns are the simple names used everywhere else.
    out["proba"] = out[f"proba_{trained['selected']}"]
    out["buy"] = out[f"buy_{trained['selected']}"]
    # Rank each day's picks by confidence, used to choose the top_k.
    out["rank"] = out.groupby("Date")["proba"].rank(method="first", ascending=False)
    return out
```

For each model, it creates:

```text
proba_decision_tree
buy_decision_tree
proba_random_forest
buy_random_forest
```

A **probability estimate** is a model output between 0 and 1. It is not a guaranteed success rate or a guaranteed chance of profit.

The project uses:

```text
probability >= 0.55 → buy = 1
probability <  0.55 → buy = 0
```

For the selected model, those columns are also copied to the shorter names `proba` and `buy`.

Finally, `rank` orders probabilities within each date. Rank 1 is the highest score. It ranks all rows on the date, including rows below the buying threshold.

For example, scores of 0.71, 0.66, 0.58, and 0.52 produce three positive signals and one skip. A signal can still be rejected by the portfolio because of existing holdings, position limits, missing quotes, or an unfilled entry rule.

The portfolio sorts eligible candidates by probability itself; it does not directly read the saved `rank` column.

Run:

<!-- walkthrough-python: inspect-signals -->
```python
latest_date = df["Date"].max()
latest = df.loc[df["Date"] == latest_date, [
    "Date", "Ticker", "proba", "buy", "rank"
]].sort_values("proba", ascending=False)

print(latest.to_string(index=False))
print("Latest positive candidates:", int(latest["buy"].sum()))
```

The checked cache produced zero latest positive candidates. A different dataset or model fit can change that.

Raising a threshold reduces or preserves the number of calls. It does not guarantee higher precision or higher profit.

Predictions are made for all rows, including fitting rows. Use eligible test rows for the final reported outcome score; do not interpret an all-row score as independent performance.

**Checkpoint:** explain why a 0.70 probability, a positive signal, and an executed simulated purchase are three different stages.

## Step 15 — Follow the basic simulation from Module 4

Open `simulate_basic` in [scripts/simulate.py](scripts/simulate.py).

**Complete file: `scripts/simulate.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: scripts/simulate.py -->
```python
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
```

It takes test rows whose future growth is known. For each model, it selects positive calls and computes:

```text
Gross profit per trade = 100 × (future growth factor − 1)
Fee per trade = 100 × 0.002 = 0.20
Net profit = gross profit − fee
```

With an invented future factor of 1.05:

```text
Gross = 100 × 0.05 = 5.00
Fee = 0.20
Net = 4.80
```

**Gross** means before costs; **net** means after costs.

The fee here is one simplified round-trip charge based on the original 100 allocation. The portfolio uses a different entry/exit fee calculation.

### Understand the capital estimate

If positions last 30 sessions, many 100 allocations can overlap. The function estimates capital using:

```text
100 × horizon × max(1, 75th percentile of positive-trade counts on active days)
```

The **75th percentile** is a value at or below which approximately three quarters of the observed counts fall.

If that count is 3 and the horizon is 30:

```text
Estimated capital = 100 × 30 × 3 = 9,000
```

Some days can be busier. The calculation also counts active trade days rather than including every zero-trade date. It is not an exact cash requirement.

The code then calculates CAGR using estimated capital and the elapsed known-outcome test period.

Run:

<!-- walkthrough-python: inspect-basic -->
```python
print(out["basic"].to_string(index=False))
```

This table sums fixed-size hypothetical trades. It does not prove that one account could finance every overlapping entry.

Also, a correct positive target can lose money after fees if the increase is small.

**Checkpoint:** calculate the net profit for a growth factor of 1.001. The gross is 0.10 and the net is −0.10 under this fee rule.

## Step 16 — Follow the cash portfolio from Module 5

Open `simulate_advanced` in [scripts/simulate.py](scripts/simulate.py).

The following is a reading excerpt from the complete `scripts/simulate.py` already shown in Step 15. Keep the settings class and both simulations together in that file; do not replace it with this excerpt.

```python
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
```

This function keeps cash and holdings while walking through the test dates. It uses the selected model's `buy` and `proba` columns.

It is more detailed than the basic sum, but still depends on simplified execution assumptions.

### Start the account

The account begins with:

```text
Cash = 10,000
Holdings = none
Equity = 10,000
Maximum simultaneous holdings = 5
```

On the first test date, it has no previous test-session signal to act on, so it stays in cash.

### Process existing holdings first

For each holding with a current quote:

1. Increase its age by one.
2. If today's low reaches the stop-loss level, sell at that level.
3. Otherwise, if today's high reaches the take-profit level, sell there.
4. Otherwise, if its age reaches the horizon, sell at today's close.
5. Add sale proceeds after the exit fee to cash.

A holding enters with age zero. Its age increases on later processed dates. Do not assume the holding convention is identical to a target measured from the previous signal date.

With an entry price of 100, the configured trigger levels would be 80 and 115.

### Consider new entries

After processing exits, the code:

1. Reads the previous test session's positive signals.
2. Sorts them by probability.
3. Removes companies already held.
4. Shortlists up to `top_k` names.
5. Counts how many of the five holding slots remain free.
6. Attempts the shortlisted names within that free-slot limit.
7. Sets the entry limit to 99% of the previous close.
8. Buys at that assumed limit if today's low reaches it.

The routine does not automatically search additional reserve candidates when one of those attempted entries fails to fill.

There are no new entries on the final test date.

### Work through cash allocation correctly

Suppose cash is 10,000, five slots are free, and three candidates fill.

The first attempted fill receives `10,000 / 5 = 2,000`. After that purchase, 8,000 cash and four slots remain, so the next receives `8,000 / 4 = 2,000`. The third also receives 2,000.

After all three, cash is 4,000. The code does not divide all cash among only the three candidates.

For each actual fill:

```text
spend = available cash / free slots
shares = spend / entry limit × (1 − fees / 2)
cash decreases by spend
```

For example, if yesterday closed at 100, the limit is 99. A 2,000 spend buys about 20.1818 shares after the code's entry-fee deduction.

The stop and take-profit levels are then based on the assumed entry of 99:

```text
Stop = 99 × 0.80 = 79.20
Take-profit = 99 × 1.15 = 113.85
```

On sale, proceeds are `shares × exit price × (1 − fees / 2)`. The 0.002 setting is approximately split between entry and exit; it is not exactly the same calculation as subtracting a flat 0.20 from each basic trade.

### Value the account at each close

**Marking to market** means valuing held investments at current prices.

```text
Equity = cash + sum(shares held × current close)
```

The saved daily columns are `Date`, `equity`, `cash`, and `positions`. Their ordered equity values form the **equity curve**.

Run:

<!-- walkthrough-python: inspect-portfolio -->
```python
daily = out["portfolio"]["daily"]

print(daily.head().to_string(index=False))
print(daily.tail().to_string(index=False))
print("Final equity:", round(out["portfolio"]["final_equity"], 2))
print("CAGR:", f'{out["portfolio"]["cagr"]:.2%}')
```

The checked cache produced final equity of about 13,325.80 and CAGR of about 7.35%, over 16 November 2022 to 4 December 2026. Four holdings remained open at the final close. These are results of this cached experiment and its assumptions.

### Read the remaining assumptions honestly

Daily OHLC gives extremes, not the order of intraday prices.

The current implementation:

- Gives stop-loss priority when both stop and take-profit levels are reached in a bar.
- Assumes fills at trigger prices without adjusting for opening gaps.
- Does not check a new position's stop or target during its entry session.
- Can reuse same-session sale proceeds for purchases without proving the sale happened before the entry.
- Omits a holding from that day's valuation if its quote is missing.
- Leaves final holdings open, valued at their final available close.
- Does not write a complete entry/exit trade ledger.

A stop-loss rule is an attempted exit, not a guaranteed maximum loss. A daily low touching an entry level also does not prove the desired quantity filled at that price.

The prediction target is close-to-later-close. This portfolio enters later at a limit and can exit early. Classification precision therefore is not the same as the portfolio's winning-trade percentage.

**Checkpoint:** explain how cash, holdings, and equity change after one purchase and sale, and name one assumption that daily data cannot resolve.

## Step 17 — Use the existing EDA notebook and interpret the report

**EDA** means exploratory data analysis: inspecting the table, its distributions, and relationships before making claims.

Open [notebooks/eda.ipynb](notebooks/eda.ipynb). Use the same `.venv` kernel and `notebooks/` working-folder convention from Step 8.

This is a separate notebook session. Its setup cell creates its own `cfg` and `df`; the system notebook's variables do not automatically appear there.

Run the EDA cells from top to bottom. They:

1. Load sources and rebuild features.
2. Assign the time periods.
3. Calculate the positive-target share using known future outcomes.
4. Draw a histogram of future growth.
5. Calculate feature/target correlations using training rows.
6. Fit the models and make predictions.
7. Summarise test positive-call precision by ticker.

A **histogram** groups numerical values into ranges and shows how many fall into each range. The line at growth factor 1 separates increases from non-increases.

**Correlation** measures a particular association between columns. It does not prove cause or future usefulness. Use fitting-period analysis when deciding which features to select.

The per-ticker table contains companies that received positive calls. An absent company may have had no selected calls, rather than perfect performance or missing source history.

Record counts with percentages. A high precision from very few calls gives limited evidence.

### Read the generated report's benchmark section carefully

The course discusses comparing a strategy with a benchmark. A **benchmark** is a reference investment or rule.

The current report contains hardcoded S&P 500 figures of 11.2% and 13.2%, described as long-period CAGRs. It does not download a buy-and-hold S&P 500 investment over the portfolio's exact dates.

Therefore, the report has a benchmark section, but it does not establish a properly matched comparison. Do not conclude that this strategy beats or underperforms the market simply by comparing its CAGR with those constants.

The displayed classification test period ends at the last row with a known future answer. The portfolio can continue through more recent dates while holding open positions. Those two displayed end dates can legitimately differ.

The course and rubric also discuss Sharpe ratio, maximum drawdown, and rolling returns. The current report does not calculate those metrics. An equity CSV is not the same as a completed risk analysis.

**Checkpoint:** explain one actual finding from your run, its sample size, and one limitation, using your own words.

## Step 18 — Understand how scripts and automation connect the course

### Create the report-writing file

Before creating `main.py`, create `scripts/report.py`. This file receives the completed table and simulation outputs, calculates the reported classification scores, and writes the six report files. It returns no new analysis table.

**Complete file: `scripts/report.py`.** Save the entire block below. Its S&P 500 constants are the current project placeholders discussed in Step 17; they are not a matched market backtest.

<!-- project-file: scripts/report.py -->
```python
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
```

Read it in three parts: select eligible test rows, write the CSV tables, then assemble the Markdown summary. The final `write_text` call replaces the generated summary on every run.

### Create the entry point

Open [main.py](main.py). It is the single entry point for the complete workflow.

The call order is:

```text
load_config()
get_data(cfg)
build_combined(cfg, data)
add_features(cfg, df)
temporal_split(cfg, df)
train_model(cfg, df)
make_predictions(cfg, trained, df)
simulate_basic(cfg, df)
simulate_advanced(cfg, df)
write_reports(cfg, df, trained, basic, portfolio)
save the selected estimator
print latest candidates
```

**Complete file: `main.py`.** Save this whole block in that file, including the imports. Then read the explanation and use the separate inspection cell to examine its output.

<!-- project-file: main.py -->
```python
"""main.py - run the WHOLE pipeline with one command:  uv run python main.py

Runs every step in order:
  1 get data -> 2 build table + features -> 3 train model
  -> 4 predict + simulate -> 5 report

Settings live in config.yaml. Set use_cache: false there to download fresh data.
"""
from __future__ import annotations
import pickle
from scripts.utils import ROOT, get_logger, load_config, data_path
from scripts import data_sources, build_dataframe, features, model, predict, simulate, report

log = get_logger()


def run(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config()
    log.info("=== START: %s (horizon %d days) ===", cfg["vertical"], cfg["horizon_days"])

    data = data_sources.get_data(cfg)                       # STEP 1  get data
    df = build_dataframe.build_combined(cfg, data)          # STEP 2a one table
    df = features.add_features(cfg, df)                     # STEP 2b features + target
    df = model.temporal_split(cfg, df)                      # STEP 3a split by date
    trained = model.train_model(cfg, df)                    # STEP 3b train + tune
    df = predict.make_predictions(cfg, trained, df)         # STEP 4a buy/skip calls
    basic = simulate.simulate_basic(cfg, df)                # STEP 4b-i basic sim
    portfolio = simulate.simulate_advanced(cfg, df)         # STEP 4b-ii realistic sim
    report.write_reports(cfg, df, trained, basic, portfolio)  # STEP 5  write results

    # Save the trained model and show the latest day's candidate signals.
    models_dir = ROOT / cfg["paths"]["models"]
    models_dir.mkdir(parents=True, exist_ok=True)
    with (models_dir / "model.pkl").open("wb") as f:
        pickle.dump(trained["models"][cfg["model"]], f)
    latest = df[(df["Date"] == df["Date"].max()) & (df["buy"] == 1)].sort_values("proba", ascending=False)
    log.info("Latest session %s - candidate BUY signals (not orders): %d",
             df["Date"].max().date(), len(latest))
    if len(latest):
        print(latest[["Date", "Ticker", "proba"]].head(cfg["simulation"]["top_k"]).to_string(index=False))
    log.info("=== DONE. Read %s/results.md ===", cfg["paths"]["reports"])
    return {"df": df, "trained": trained, "basic": basic, "portfolio": portfolio}


if __name__ == "__main__":
    run()
```

Some functions return a table, some return a dictionary, and the reporting function writes files. The data does not begin as one universal DataFrame: it starts as separate source tables, is combined, and later travels alongside models and simulation outputs.

The bottom of `main.py` calls `run()` when you execute the file as a script. Importing `run` into a notebook lets the notebook call that same function.

### Understand what the saved model contains

`models/model.pkl` is a pickle file containing the selected fitted estimator.

It does not include the whole `trained` dictionary, all feature metadata, a frozen combined table, or a separate scoring-only workflow. The current main command rebuilds the workflow and refits rather than simply loading that saved model for inference.

### Review the existing optional components

These files already exist in the project and relate to course/project extensions. They are not needed for the first successful run.

| Component | How it is used | What it currently provides |
|---|---|---|
| [dashboard/app.py](dashboard/app.py) | Optional Streamlit application | Charts of cached prices and macro series |
| [Dockerfile](Dockerfile) | Container build instructions | A packaged environment that runs main.py |
| [GitHub Actions workflow](.github/workflows/run.yml) | Scheduled/manual GitHub runner | Executes the pipeline on a weekday schedule or manual trigger |

The dashboard is a data explorer. It does not currently provide complete monitoring of model quality, orders, or portfolio risk.

If you choose to run that existing optional dashboard, use the terminal from Bellwether:

```bash
uv sync --locked --extra dashboard
uv run --frozen streamlit run dashboard/app.py --server.address localhost
```

It needs cached data from the pipeline. Stop it with Control+C in its terminal when finished.

The existing Docker route, for a learner who already has Docker available, is:

```bash
docker build -t bellwether .
docker run --rm bellwether
```

The first command builds the image; the second starts its pipeline. The plain command writes outputs inside the container, and `--rm` removes the container afterwards. Use the normal local run when you want straightforward access to host report files. The container route was not executed for this walkthrough.

### Understand the actual schedule

The workflow declares 22:00 UTC on weekdays and a manual trigger. A workflow file must be present in the GitHub repository with Actions available before it can run there.

A fresh runner usually has no raw cache, so it must download the sources even with `use_cache: true`.

The file contains a TODO to retain outputs outside the temporary runner. It does not currently establish persistent report storage, incremental updates, or successful cloud deployment.

A schedule's existence is therefore evidence of scheduling configuration, not proof that an operational deployment is complete.

**Checkpoint:** explain why a cached source run, a frozen transformed-table run, and a saved-model-only prediction run are different. Only the first is implemented as a current cached mode.

## Step 19 — Check exactly which course material is captured

Bellwether implements the course's complete sequence from sources through reporting and reusable execution. It does not reproduce every lecture experiment or every optional rubric feature.

Use this table when moving between the lessons and the project:

| Course topic | Current project coverage |
|---|---|
| Daily OHLCV histories and ticker identifiers | Implemented for the configured US stock universe |
| yfinance plus FRED | Implemented, including raw caches |
| Potential-GDP/CPI growth and rate inputs | Implemented, with unresolved release/vintage timing |
| One company/date table and named feature groups | Implemented |
| Price lags, moving averages, range, volatility, log-volume | Implemented |
| Month, weekday, and ticker dummies | Implemented |
| Future growth and binary direction targets | Implemented, with unknown-label handling still needing correction |
| Time-ordered training, validation, and test | Implemented, with overlapping target windows still unresolved |
| Decision Tree and Random Forest | Implemented |
| Tree-depth tuning and validation precision | Implemented |
| Probability threshold and daily candidate ranking | Implemented |
| Basic vectorised strategy and approximate capital return | Implemented |
| Cash reinvestment, position limits, cheaper entry, stop and target | Implemented with the assumptions in Step 16 |
| Target distribution, correlations, and per-ticker analysis | Present in the EDA notebook |
| Scripts and an end-to-end demonstration notebook | Implemented |
| IPO scraping and the wider source tour | Remain in the lecture materials |
| Eurostat, company-statement features, and wider asset histories | Remain in the lecture materials |
| TA-Lib's large indicator and candlestick-pattern collections | Not added to the current project |
| Lecture hand-rule comparisons and unique-correct-prediction analysis | Not reproduced in the current project |
| ARIMA, logistic regression, and neural-network experiments | Not implemented here |
| Month-plus-week-of-month experiments | Not implemented here |
| Extensive threshold sweeps and classification curves | Not reproduced; current threshold is configured directly |
| Matched benchmark, Sharpe, drawdown, and rolling-return analysis | Not completed in the current report |
| Separate frozen combined-table regime | Not implemented |
| Incremental storage and durable scheduled outputs | Not implemented |

These distinctions matter. Reading about a topic or declaring a package does not mean the project executes it. For example, the optional XGBoost dependency declaration is not an implemented XGBoost model.

To study those additional lecture experiments, return to the corresponding original notebook and revised module note. They do not need to be inserted into this first execution route.

The smaller current implementation can support the core capstone route. It should not be described as a full reproduction of every lecture cell or as free of the identified methodological limitations.

## Step 20 — Write your findings and make the intended files shareable

Write your findings in the project's `README.md` so they survive generated-report updates.

Explain these points in connected prose:

- The question, company universe, horizon, and sources.
- What one table row means.
- Which inputs are features and which fields are future answers.
- How settings were chosen.
- When a signal becomes a simulated entry and exit.
- How fees, cash limits, and open positions are handled.
- What the model scores and simulations actually show.
- Which limitations prevent stronger conclusions.
- The exact setup/run commands and output locations.

Do not copy a lecture's performance table and present it as your project's run. Keep the run's data end date and configuration with your findings.

### Inspect the current Git exclusions

**Git** tracks selected versions of files. A **repository** is the collection managed by Git.

This project already has a Git repository, so do not repeat `git init` or replace its remote just to execute it.

From Bellwether, run:

```bash
git status --short
git check-ignore -v step-by-step-process.md reports/results.md
```

There is a concrete issue: [.gitignore](.gitignore) contains `*.md` followed by `!README.md`. This allows the README but can hide this walkthrough and the generated Markdown report.

A local file being readable on your computer does not mean it will be uploaded.

If you want the walkthrough and report tracked, add these exceptions after the broad Markdown rule:

```gitignore
!step-by-step-process.md
!reports/results.md
```

Preserve the exclusions for `local_data/`, `models/`, `.venv/`, and `.env`. The official course asks you to provide source access or a download link instead of submitting data files to GitHub.

Recheck `git status --short` after editing exclusions. Once no rule ignores a file, `git check-ignore` can print nothing and return a nonzero status; that does not mean the project execution failed.

Review the files you intend to stage. Avoid uploading raw tables, large data exports, or local environments.

**Checkpoint:** explain why the README is preserved across runs while the generated report can be overwritten or ignored by Git.

## Step 21 — Check the minimum capstone evidence

The [official rubric](https://github.com/DataTalksClub/stock-markets-analytics-zoomcamp/blob/main/projects/README.md), checked on 12 December 2026, has six specific minimum areas. It is not a requirement to implement every lecture model.

| Minimum area | Evidence to show |
|---|---|
| Problem | README explains the question |
| Data | Course sources and features |
| Transformations | Combined DataFrame and named feature sets |
| Model | At least one Decision Tree or Random Forest |
| Strategy | At least one vector strategy with approximate return on capital |
| Workflow | Logic in scripts plus an end-to-end notebook showing latest signals |

Also present your individual results and complete the required three peer reviews. The official maximum is 36 project points, with additional peer-review points.

Use this execution checklist:

- [ ] I can open the correct folder and explain what the main files do.
- [ ] The environment installs from the existing lock file.
- [ ] The core imports succeed.
- [ ] The one-command pipeline finishes.
- [ ] I can find all six generated report files.
- [ ] I know the source data's actual end date.
- [ ] I can run the system notebook with the project kernel and expected working folder.
- [ ] I can explain an input, a target, a model score, and a net trade.
- [ ] I can explain how cash and held shares produce equity.
- [ ] I can run the existing EDA notebook and discuss my own findings.
- [ ] My descriptions acknowledge the current timing, target, execution, and benchmark limitations.
- [ ] The intended documentation is tracked and data files are excluded.

Successful execution and minimum-area evidence are distinct from a claim that every optional point has been earned.

As checked on 12 December 2026, the official second-attempt submission deadline is **13 December 2026 at 23:59:59 GMT**, and the three peer reviews are due **21 December 2026 at 23:59:59 GMT**. Use the official [submission page](https://datatalks.club/courses/sma-zoomcamp-2026/project/project2) and [peer-review page](https://datatalks.club/courses/sma-zoomcamp-2026/project/project2/eval). Verify those instructions again if reading this later.

## Step 22 — If a step does not work, locate the cause

Read the complete error message. A **traceback** lists the path through the code that led to an error; its last line usually names the immediate problem.

| Symptom | What to check first |
|---|---|
| uv is not found | Finish uv installation, reopen the terminal if required, and check its version |
| main.py cannot be found | Run pwd and ls; return to the Bellwether folder |
| A package cannot be imported | Run uv sync --locked and use uv run --frozen or the project's notebook kernel |
| The lock-file check fails | Confirm you are using the matching pyproject.toml and uv.lock; do not silently upgrade dependencies as a workaround |
| A ticker returns no rows | Check the exact symbol and source/network error; it can also be a temporary provider failure |
| A first run tries the internet despite caching | Check whether all seven required raw cache files exist |
| The company list looks unchanged | Inspect prices.parquet; changing universe does not invalidate that cache |
| “Latest” signals use an old date | Read the cached data date; caching does not refresh existing files |
| A notebook cannot find ../config.yaml or ../reports | Check its kernel working folder using Step 8 |
| A notebook cannot import main or scripts | Run its setup from notebooks/ so the parent-folder import resolves |
| A later inspection says out or df is undefined | Run the system notebook's pipeline cell and Step 8 inspection setup first |
| No latest candidate table appears | Check whether any latest probabilities pass the threshold; zero positive calls can be valid |
| Precision is below the baseline | The run can still be correct; investigate and report the result honestly |
| Precision is unusually high | Check feature availability, target columns, time windows, and fitting/evaluation rows; do not use a percentage cutoff as proof of leakage |
| Written conclusions disappear after rerunning | Keep maintained findings in README; results.md is regenerated |
| Documentation is absent on GitHub | Inspect the broad Markdown ignore rule before assuming it was tracked |

If you need help, provide the command or notebook cell, the full traceback, and whether you were in the project root or `notebooks/`. Include the relevant configuration and source date.

When sharing this guide with ChatGPT, provide the file or its text. A path or local link alone does not include the linked source files. For a code-specific question, include the relevant function or error too.

You are ready to explain this project when you can trace one company/date row from its source through its features, prediction, simulated decision, and saved result, while distinguishing the implementation's assumptions from verified findings.

## Build the project file by file

Use this route if you want to write the implementation while following the lesson. If you only want to run the existing project, Steps 1–7 are enough.

Create one file at a time. Copy its complete block, save it, read the explanation, and check that you understand its inputs and outputs. Keep the original course copy available for comparison.

### Prepare a separate learning folder

Start in the original Bellwether folder from Step 2. The following terminal commands create a sibling learning copy. Choose an unused folder name if `bellwether-practice` already exists.

```bash
mkdir ../bellwether-practice
mkdir ../bellwether-practice/scripts ../bellwether-practice/notebooks
mkdir ../bellwether-practice/local_data ../bellwether-practice/models ../bellwether-practice/reports
cp uv.lock ../bellwether-practice/uv.lock
cd ../bellwether-practice
```

Here `..` means the parent folder. These commands do not copy the implementation: you will create its files using the blocks below and in the main steps.

The machine-generated `uv.lock` should be copied unchanged rather than typed by hand. If this guide is shared on its own, provide the existing lock file alongside it. That file records dependency versions; it is separate from the source code printed here.

The folder will eventually contain:

```text
bellwether-practice/
├── config.yaml
├── pyproject.toml
├── uv.lock
├── .gitignore
├── main.py
├── scripts/
│   ├── __init__.py
│   ├── utils.py
│   ├── data_sources.py
│   ├── build_dataframe.py
│   ├── features.py
│   ├── model.py
│   ├── predict.py
│   ├── simulate.py
│   └── report.py
├── notebooks/
│   ├── system_test.ipynb
│   └── eda.ipynb
├── local_data/
├── models/
└── reports/
```

A code file is not the same as a notebook cell. For example, save the complete `features.py` block under `scripts/features.py`; do not paste the module into a notebook and expect its relative imports to work there.

A few Python forms recur in these files:

| Code form | What it means here |
|---|---|
| import pandas as pd | Load pandas and use the short name pd |
| from .utils import get_logger | Import a helper from this same scripts package |
| def function_name(...): | Define a reusable function with the listed inputs |
| return value | Send a function's result back to its caller |
| cfg["universe"] | Read the universe entry from the settings dictionary |
| for ticker in ... | Repeat the indented instructions for each ticker |
| if condition: | Run the indented instructions when the condition is true |
| cfg: dict or -> pd.DataFrame | Type hints describing an input or output; they do not create the value |

Keep the indentation and quoted strings when copying. Lines starting with # are comments, and the opening triple-quoted text describes the file or function.

Create the files in this order:

| Order | File | Where its complete code appears |
|---|---|---|
| 1 | config.yaml | Immediately below |
| 2 | pyproject.toml | Immediately below |
| 3 | .gitignore | Immediately below |
| 4 | scripts/__init__.py | Immediately below |
| 5 | scripts/utils.py | Immediately below |
| 6 | scripts/data_sources.py | Step 9 |
| 7 | scripts/build_dataframe.py | Step 10 |
| 8 | scripts/features.py | Step 11 |
| 9 | scripts/model.py | Step 12; Step 13 explains its training section |
| 10 | scripts/predict.py | Step 14 |
| 11 | scripts/simulate.py | Step 15; Step 16 explains its portfolio section |
| 12 | scripts/report.py | Step 18, before main.py |
| 13 | main.py | Step 18 |
| 14 | notebooks/system_test.ipynb | The notebook cell sequence below |
| 15 | notebooks/eda.ipynb | The notebook cell sequence below |

For a file that covers two lesson steps, copy the complete file once. The later excerpt helps you read it; it is not a second version to save over the full file.

### Create config.yaml

These are the existing project settings. The dictionary groups sources, model choices, simulation rules, and output paths. Step 4 explains their meaning, including the actual position-limit behaviour.

**Complete file: `config.yaml`.**

<!-- project-file: config.yaml -->
```yaml
# config.yaml — all the settings in one place (the project's "control panel").

project_name: bellwether
vertical: "Ten large US companies"

# The companies we study. A small set so it runs fast; grow it for your real project.
universe: [MSFT, AAPL, GOOG, NVDA, AMZN, META, JPM, LLY, V, AVGO]

start_date: "2000-01-01"     # ~25 years of history
horizon_days: 30             # predict 30 trading days ahead

# Split the dates in time order (never shuffle).
split:
  train_prop: 0.70
  val_prop: 0.15
  test_prop: 0.15

# The models and the one setting we tune (tree depth).
model: random_forest         # "decision_tree" or "random_forest"
depth_grid: [4, 7, 10]       # tree depths to try on the validation set
rf_n_estimators: 100         # number of trees in the Random Forest

# Buy only when the model is at least this confident.
threshold: 0.55

# The trading simulation knobs.
simulation:
  initial_capital: 10000
  fees: 0.002                # 0.2% round trip (0.1% buy + 0.1% sell)
  top_k: 5                   # buy at most this many stocks per day
  stop_loss: 0.80            # sell if the price drops 20%
  take_profit: 1.15          # sell if the price rises 15%
  lower_entry: 0.99          # only buy if the next day's low reaches 99% of the close

use_cache: true              # true = use saved data (fast); false = download fresh

paths:
  local_data: local_data
  models: models
  reports: reports
```

### Create pyproject.toml

This is the existing dependency declaration. Save it beside the copied uv.lock. The optional extras listed here do not mean that extra models have been implemented; the core workflow uses the two tree models already explained.

**Complete file: `pyproject.toml`.**

<!-- project-file: pyproject.toml -->
```toml
# pyproject.toml — the project's identity and its library list (managed with uv).
# Install everything with `uv sync`; run things with `uv run python main.py`.
[project]
name = "bellwether"
version = "0.1.0"
description = "Bellwether — ML trading signals and strategy backtesting for US equities."
requires-python = ">=3.11"
dependencies = [
    "pandas>=2.2",
    "numpy>=1.26",
    "yfinance>=0.2.66",
    "pandas-datareader>=0.10",   # FRED economic data
    "scikit-learn>=1.5",         # Decision Tree / Random Forest
    "matplotlib>=3.8",
    "plotly>=5.22",
    "pyyaml>=6.0",               # reads config.yaml
    "pyarrow>=16.0",             # read/write .parquet files
]

# Optional extras — install only if you attempt these. Keeps the core install easy.
[project.optional-dependencies]
dashboard = ["streamlit>=1.36"]     # bonus: a web dashboard
extra-models = ["xgboost>=2.0"]     # bonus: a stronger model
# ta-lib is a C library and is fiddly to install — see step-by-step-process.md.

[tool.uv]
# Keep this project standalone (do not attach it to a parent uv workspace).
package = false

[dependency-groups]
dev = [
    "ipykernel>=7.4.0",
]
```

After saving those two files, run these terminal commands from `bellwether-practice`:

```bash
uv sync --locked
uv run --frozen python -c "import pandas, sklearn, yaml, pyarrow; print('Environment ready')"
```

Expected: `Environment ready`. The first installation can require internet. Return to Step 3 if uv is not available.

### Create .gitignore

These are the existing project exclusions. They keep raw data, saved estimators, and the environment out of Git. The broad Markdown rule still has the behaviour explained in Step 20; preserve your own findings in README.md.

**Complete file: `.gitignore`.** The leading dot is part of its filename.

<!-- project-file: .gitignore -->
```gitignore
# Never upload data, secrets, or the virtual environment to GitHub.
.venv/
__pycache__/
*.pyc
.env
local_data/*
!local_data/.gitkeep
models/*
!models/.gitkeep
.ipynb_checkpoints/
*.md
!README.md
```

### Create scripts/__init__.py

This file identifies the scripts folder as a Python package. Its current content is an explanatory module docstring. You do not execute it as a separate project stage.

**Complete file: `scripts/__init__.py`.**

<!-- project-file: scripts/__init__.py -->
```python
"""The Bellwether pipeline, split into one small module per step.

Read the steps in this order:
  data_sources     get the data (prices + economy)
  build_dataframe  one combined table
  features         build the features and target
  model            train + tune
  predict          turn the model into buy/skip calls
  simulate         backtest and count the money
"""
```

### Create scripts/utils.py

The shared helpers find the project root, load YAML settings, create data paths, and format progress logs. ROOT is derived from this file location, so the same code works in your separate practice folder.

**Complete file: `scripts/utils.py`.**

<!-- project-file: scripts/utils.py -->
```python
"""Small shared helpers: read the config, set up logging, build file paths."""
from __future__ import annotations
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # the project root folder


def get_logger(name: str = "bellwether") -> logging.Logger:
    """Return a logger that prints tidy, timestamped messages."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%H:%M:%S"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def load_config(path: str | Path = ROOT / "config.yaml") -> dict:
    """Load config.yaml into a plain Python dictionary."""
    import yaml  # from pyyaml
    with open(path) as f:
        return yaml.safe_load(f)


def data_path(cfg: dict, filename: str) -> Path:
    """Build a path inside the local_data/ folder (where cached files live)."""
    folder = ROOT / cfg["paths"]["local_data"]
    folder.mkdir(parents=True, exist_ok=True)
    return folder / filename
```

Check the shared helpers from the practice project root:

```bash
uv run --frozen python -c "from scripts.utils import load_config; print(load_config()['project_name'])"
```

Expected: `bellwether`, the value stored in config.yaml. Your learning folder can have a different name without changing that setting.

### Create the pipeline files and check the imports

Now create the remaining Python files using the table above. Save all of them before importing main.py, because main.py imports the whole workflow.

A line such as `from .utils import get_logger` means “use utils from this same scripts package.” Run the entry point from the project root; do not execute `python scripts/model.py` as a standalone stage.

After saving an individual file, you can check its Python syntax from the practice root. For example:

```bash
uv run --frozen python -m py_compile scripts/data_sources.py
```

Replace that filename with the file you just created. No output means the syntax check passed. It does not download data or prove that the complete workflow works; the next two checks cover imports and execution.

After all source files are saved, run:

```bash
uv run --frozen python -c "from scripts import data_sources, build_dataframe, features, model, predict, simulate, report; print('Pipeline modules import successfully')"
```

Expected: `Pipeline modules import successfully`. This checks imports without downloading data or fitting models.

Then run the workflow:

```bash
uv run --frozen python main.py
```

An empty practice data folder has no cached sources, so the first run must download them. If you are reproducing the saved offline experiment, copy the seven existing Parquet source files listed in Step 5 into the practice local_data folder first. Do not confuse the existence of an empty folder with the existence of its cache files.

Use Steps 6 and 7 to check the logs, six report files, and saved estimator. The project root is now the practice folder, so its generated files stay in that folder.

### Create the system notebook, one cell at a time

In your editor, create a new notebook named `notebooks/system_test.ipynb` and select the practice project's `.venv/bin/python` kernel. The editor saves the notebook structure; you only need to enter the cells below, in order.

Use the working-folder check from Step 8 before running the cells. The relative report paths assume the kernel is working in `notebooks/`.

These are the current system notebook's code cells. The first calls the same main workflow and writes its outputs. Later cells read and display those outputs.

**Code cell 1.** Import the project and run the complete pipeline. Expected: progress logs followed by the four returned dictionary keys.

<!-- notebook-cell: notebooks/system_test.ipynb:1 -->
```python
import sys; sys.path.append('..')
import pandas as pd, matplotlib.pyplot as plt
from main import run
out = run()                       # data -> table -> features -> model -> predict -> simulate -> report
print('keys:', list(out))
```

**Code cell 2.** Read model precision, signal counts, and the baseline from the generated CSV.

<!-- notebook-cell: notebooks/system_test.ipynb:2 -->
```python
pd.read_csv('../reports/model_scores.csv')
```

**Code cell 3.** Read the basic simulation table with its approximate capital assumptions.

<!-- notebook-cell: notebooks/system_test.ipynb:3 -->
```python
pd.read_csv('../reports/basic_simulations.csv')
```

**Code cell 4.** Print the portfolio summary and plot daily equity. The hardcoded S&P figures in this existing cell have the limitations explained in Step 17.

<!-- notebook-cell: notebooks/system_test.ipynb:4 -->
```python
print('final value: $%.0f' % out['portfolio']['final_equity'])
print('CAGR: %.1f%%' % (100 * out['portfolio']['cagr']))
print('S&P 500 benchmark: 11.2%% (30y) / 13.2%% (5y)')
daily = pd.read_csv('../reports/portfolio_daily.csv', parse_dates=['Date'])
daily.plot(x='Date', y='equity', title='Portfolio value over the test period')
plt.ylabel('$'); plt.show()
```

**Code cell 5.** Display the latest dated signal table. Positive and skipped candidates can both appear.

<!-- notebook-cell: notebooks/system_test.ipynb:5 -->
```python
pd.read_csv('../reports/latest_signals.csv').head(10)
```

### Create the EDA notebook, one cell at a time

Create a separate notebook named `notebooks/eda.ipynb`, select the same practice environment, and use the same working-folder check. This notebook has its own variables; it does not inherit out or df from the system notebook.

The following are the current EDA notebook's code cells. Run each one in order. The last cell trains the models again as part of this notebook's analysis.

**Code cell 1.** Load sources, rebuild the table and features, and assign split labels. Expected: a table shape and a few company/date rows.

<!-- notebook-cell: notebooks/eda.ipynb:1 -->
```python
import sys; sys.path.append('..')
import pandas as pd, matplotlib.pyplot as plt
from scripts.utils import load_config
from scripts import data_sources, build_dataframe, features, model, predict

cfg = load_config('../config.yaml')
data = data_sources.get_data(cfg)                      # Module 1: cached prices + FRED
df = build_dataframe.build_combined(cfg, data)         # Module 2: one table
df = features.add_features(cfg, df)                    # Module 2: features + target
df = model.temporal_split(cfg, df)                     # Module 3: train/val/test
print('rows x cols:', df.shape)
df[['Date','Ticker','Close','growth_30d','growth_future_30d','is_positive_growth_30d_future','split']].head()
```

**Code cell 2.** Calculate the positive-target share using rows whose future growth is known, including a breakdown by split.

<!-- notebook-cell: notebooks/eda.ipynb:2 -->
```python
known = df[df['growth_future_30d'].notna()]   # drop the last 30 days (future not known yet)
print('positive-growth share (all):', round(known['is_positive_growth_30d_future'].mean(), 3))
known.groupby('split')['is_positive_growth_30d_future'].mean().round(3)
```

**Code cell 3.** Draw the distribution of future growth. The vertical line at 1 marks an unchanged price factor.

<!-- notebook-cell: notebooks/eda.ipynb:3 -->
```python
df['growth_future_30d'].dropna().hist(bins=60)
plt.axvline(1.0, color='red', linestyle='--')
plt.title('Distribution of 30-day future growth (1.0 = no change)')
plt.xlabel('future price / today price'); plt.show()
```

**Code cell 4.** Calculate training-period feature correlations with future growth. This is exploratory association, not proof of causation.

<!-- notebook-cell: notebooks/eda.ipynb:4 -->
```python
from scripts.features import feature_columns
feats = feature_columns(df)
train = df[df['split'] == 'train']
corr = (train[feats + ['growth_future_30d']].corr(numeric_only=True)['growth_future_30d']
        .drop('growth_future_30d').sort_values())
print('Most NEGATIVE:'); print(corr.head(8).round(3))
print('\nMost POSITIVE:'); print(corr.tail(8).round(3))
```

**Code cell 5.** Fit the existing models and show positive-call precision by ticker on eligible test rows. Keep the call count with each percentage.

<!-- notebook-cell: notebooks/eda.ipynb:5 -->
```python
trained = model.train_model(cfg, df)
dfp = predict.make_predictions(cfg, trained, df)
test = dfp[(dfp['split'] == 'test') & dfp['growth_future_30d'].notna()]   # future must be known
buys = test[test['buy'] == 1]
by_ticker = pd.DataFrame({
    'buys': buys.groupby('Ticker').size(),
    'precision_when_buy': buys.groupby('Ticker')['is_positive_growth_30d_future'].mean().round(3),
}).sort_values('precision_when_buy', ascending=False)
by_ticker
```

### Finish one complete learning pass

Before changing settings, explain the input and output of each file in the creation-order table. Then trace one row through its source price, past feature, future answer, probability, signal, and simulated money outcome.

Keep the observed outputs beside your notes. If a result differs from the checked snapshot, first compare data dates, cached companies, configuration, dependency versions, and the original source files.

This build route recreates the core pipeline and the two notebooks. The optional dashboard, container, and scheduled workflow described in Step 18 belong to the original project; use that original folder for those existing optional commands.

When the practice implementation works, write your own README using Step 20. The original project already has Git history, while this new practice folder does not. If you decide to track the practice folder, run `git init` there once, then review its exclusions and intended files before staging.

The supplied code is the current course-based project implementation. The limitations described in Steps 10–17 remain part of what you need to understand; running the code successfully does not remove them.
