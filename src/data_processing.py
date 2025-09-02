# src/data_processing.py
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict

from .utils import log, load_config, ensure_dir, save_dataframe_csv


def load_raw_data(raw_dir: Path) -> Dict[str, pd.DataFrame]:
    """
    Load all CSVs from the raw directory into memory.

    Args:
        raw_dir: Directory containing per-ticker CSVs.

    Returns:
        Dictionary {ticker: DataFrame}.
    """
    data = {}
    for file in Path(raw_dir).glob("*.csv"):
        try:
            ticker = file.stem.upper()
            df = pd.read_csv(file, index_col=0, parse_dates=True)
            if "Close" not in df.columns:
                raise ValueError("Missing Close column")
            data[ticker] = df
        except Exception as e:
            log.error("❌ Failed to load %s: %s", file, e)
    log.info("📥 Loaded %d tickers from %s", len(data), raw_dir)
    return data


def clean_data(data: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """
    Clean stock data (fill missing values, drop invalid rows).

    Args:
        data: Dict of ticker → DataFrame.

    Returns:
        Cleaned dict of ticker → DataFrame.
    """
    cleaned = {}
    for ticker, df in data.items():
        df = df.copy()
        df = df.ffill().bfill()  # fill missing values
        df = df.dropna(subset=["Close"])
        if not df.empty:
            cleaned[ticker] = df
        else:
            log.warning("⚠️ Dropped empty dataframe for %s", ticker)
    log.info("🧹 Cleaned dataset: %d valid tickers", len(cleaned))
    return cleaned


def compute_returns(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Compute daily log returns for all tickers.

    Args:
        data: Dict of ticker → DataFrame with 'Close'.

    Returns:
        DataFrame of returns with tickers as columns.
    """
    rets = {}
    for ticker, df in data.items():
        df = df.sort_index()
        rets[ticker] = np.log(df["Close"] / df["Close"].shift(1))
    returns = pd.DataFrame(rets).dropna(how="all")
    log.info("📊 Computed returns for %d tickers, %d rows", returns.shape[1], returns.shape[0])
    return returns


def process_data(raw_dir: Path | None = None, save: bool = True) -> pd.DataFrame:
    """
    Load, clean, and compute returns for all stocks in raw_dir.

    Args:
        raw_dir: Directory of raw stock CSVs (default: from config).
        save: Save processed returns CSV.

    Returns:
        DataFrame of processed returns.
    """
    cfg = load_config(None)
    if raw_dir is None:
        raw_dir = Path(cfg["paths"]["raw"])
    proc_dir = Path(cfg["paths"]["processed"])
    ensure_dir(proc_dir)

    # Pipeline
    raw_data = load_raw_data(raw_dir)
    cleaned_data = clean_data(raw_data)
    returns = compute_returns(cleaned_data)

    if save:
        save_path = proc_dir / "returns.csv"
        save_dataframe_csv(returns, save_path)
        log.info("💾 Saved processed returns -> %s", save_path)

    return returns


if __name__ == "__main__":
    df = process_data()
    print("Processed returns shape:", df.shape)
