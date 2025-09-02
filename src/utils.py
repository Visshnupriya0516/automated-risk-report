# src/utils.py
from __future__ import annotations
import os, logging, json
from pathlib import Path
from typing import Any, Dict

try:
    import yaml  # optional dependency
except ImportError:
    yaml = None

# Logging setup
_LOG_FMT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
logging.basicConfig(level=logging.INFO, format=_LOG_FMT)
log = logging.getLogger("auto_risk")

# Default project paths (relative to project root)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATHS = {
    "raw": str(PROJECT_ROOT / "data" / "raw"),
    "processed": str(PROJECT_ROOT / "data" / "processed"),
    "reports": str(PROJECT_ROOT / "data" / "reports"),
    "tickers": str(PROJECT_ROOT / "data" / "sp500_tickers.csv"),
}

def ensure_dir(path: str | Path) -> Path:
    """Ensure directory exists and return Path object."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def load_config(path: str | None = None) -> Dict[str, Any]:
    """
    Load config from YAML or JSON file.
    If no config found, fall back to defaults.
    """
    if path is None:
        path = PROJECT_ROOT / "config.yaml"
    else:
        path = Path(path)

    if not path.exists():
        log.warning("⚠️ Config file %s not found, using defaults.", path)
        return {"paths": DEFAULT_PATHS}

    text = path.read_text(encoding="utf-8")
    cfg: Dict[str, Any] = {}

    if yaml and path.suffix.lower() in (".yml", ".yaml"):
        try:
            cfg = yaml.safe_load(text) or {}
        except Exception as e:
            log.error("Could not parse YAML config: %s", e)
    else:
        try:
            cfg = json.loads(text)
        except Exception as e:
            log.error("Could not parse JSON config: %s", e)

    # Merge with defaults
    cfg_paths = cfg.get("paths", {})
    paths = DEFAULT_PATHS.copy()
    for key in paths:
        if key in cfg_paths:
            paths[key] = cfg_paths[key]
        ensure_dir(paths[key])

    cfg["paths"] = paths
    return cfg

def save_dataframe_csv(df, path: str | Path, index: bool = True, encoding: str = "utf-8-sig"):
    """Save a DataFrame to CSV with logging and directory creation."""
    p = Path(path)
    ensure_dir(p.parent)
    df.to_csv(p, index=index, encoding=encoding)
    rows = len(df) if hasattr(df, "__len__") else -1
    log.info("💾 Saved CSV: %s (%d rows)", p, rows)

def excel_engine_for(path: str) -> str:
    """Pick appropriate Excel engine based on extension."""
    p = str(path).lower()
    if p.endswith(".xlsx"):
        return "openpyxl"
    if p.endswith(".xls"):
        return "xlrd"
    return "openpyxl"
