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
