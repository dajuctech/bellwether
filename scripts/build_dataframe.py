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
