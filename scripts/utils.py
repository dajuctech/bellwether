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
