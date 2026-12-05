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
