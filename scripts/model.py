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
