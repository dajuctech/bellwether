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
