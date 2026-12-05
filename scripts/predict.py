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
