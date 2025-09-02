# src/data_ingestion_sp500.py
from __future__ import annotations
import os, time
from typing import List
from pathlib import Path
import pandas as pd

from .utils import log, load_config, ensure_dir

# Optional yfinance import
try:
    import yfinance as yf
    _HAS_YF = True
except Exception:
    _HAS_YF = False

WIKI_SP500_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


def get_sp500_tickers(save_path: str | None = None) -> List[str]:
    """
    Scrape S&P 500 tickers from Wikipedia and optionally save them to CSV.
    """
    log.info("📥 Scraping S&P500 tickers from Wikipedia...")

    try:
        tables = pd.read_html(WIKI_SP500_URL)
        df = tables[0]
        if "Symbol" not in df.columns:
            raise KeyError("Wikipedia table format changed.")
        tickers = df["Symbol"].astype(str).str.strip().tolist()
    except Exception as e:
        log.error("❌ Failed to scrape tickers: %s", e)
        return []

    if save_path:
        save_path = Path(save_path)
        ensure_dir(save_path.parent)
        pd.DataFrame({"Ticker": tickers}).to_csv(save_path, index=False)
        log.info("💾 Saved tickers CSV to %s", save_path)

    return tickers


def fetch_sp500_data(
    start: str = "2024-01-01",
    end: str = "2024-12-31",
    save: bool = True,
    batch_size: int = 50,
    combine: bool = True,
    sleep_secs: int = 1,
) -> str:
    """
    Fetch OHLCV data for all S&P 500 tickers.

    Args:
        start: Start date for historical data.
        end: End date for historical data.
        save: Save per-ticker CSVs.
        batch_size: Number of tickers to fetch per batch.
        combine: Save one combined CSV file with all tickers.
        sleep_secs: Seconds to wait between batches (rate limiting).
    """
    cfg = load_config(None)
    out_dir = Path(cfg["paths"]["raw"]) / "sp500"
    ensure_dir(out_dir)

    tickers = get_sp500_tickers(save_path=cfg["paths"].get("tickers"))
    if not tickers:
        log.error("⚠️ No tickers retrieved. Aborting fetch.")
        return str(out_dir)

    log.info("Found %d tickers", len(tickers))

    all_data = []
    n = len(tickers)

    for i in range(0, n, batch_size):
        batch = tickers[i:i + batch_size]
        log.info("⬇️ Downloading batch %d–%d ...", i + 1, min(n, i + batch_size))

        data = None
        if _HAS_YF:
            try:
                data = yf.download(
                    batch,
                    start=start,
                    end=end,
                    group_by="ticker",
                    threads=True,
                    progress=False,
                    auto_adjust=False,
                )
            except Exception as e:
                log.warning("⚠️ Batch download failed: %s — falling back to per-ticker.", e)

        for ticker in batch:
            try:
                if data is not None and ticker in data:
                    df = data[ticker].dropna()
                    if df.empty:
                        raise ValueError("Empty data from batch download.")
                else:
                    # Try fetching single ticker
                    if _HAS_YF:
                        df = yf.download(ticker, start=start, end=end, progress=False)
                        if df.empty:
                            raise ValueError("Empty data from single ticker.")
                    else:
                        raise RuntimeError("yfinance not installed.")

                if save:
                    out_path = out_dir / f"{ticker}.csv"
                    df.to_csv(out_path)
                if combine:
                    all_data.append(df.assign(Ticker=ticker))

                log.info("✅ Saved %s (%d rows)", ticker, len(df))

            except Exception as exc:
                log.error("❌ Failed to fetch %s: %s (using dummy data)", ticker, exc)
                df = pd.DataFrame(
                    {"Open": [100.0], "High": [101.0], "Low": [99.0],
                     "Close": [100.0], "Volume": [100000]},
                    index=pd.date_range(start, periods=1),
                )
                if save:
                    (out_dir / f"{ticker}.csv").write_text(df.to_csv(index=True))
                if combine:
                    all_data.append(df.assign(Ticker=ticker))

        time.sleep(sleep_secs)  # Be polite with API

    if combine and all_data:
        combined = pd.concat(all_data)
        combined.to_csv(out_dir / "sp500_all.csv")
        log.info("💾 Saved combined dataset with %d rows", len(combined))

    log.info("🏁 S&P500 ingestion complete. CSVs written to %s", out_dir)
    return str(out_dir)


if __name__ == "__main__":
    fetch_sp500_data(start="2024-01-01", end="2024-01-10", save=True)
