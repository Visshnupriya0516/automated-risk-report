# src/data_ingestion.py
from __future__ import annotations
from typing import List, Dict, Optional
from pathlib import Path
import pandas as pd
from .utils import log, load_config, ensure_dir

# optional yfinance
try:
    import yfinance as yf
    _HAS_YF = True
except Exception:
    _HAS_YF = False

DEFAULT_TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]


def fetch_all_stocks(
    start: str = "2024-01-01",
    end: str = "2024-01-10",
    tickers: Optional[List[str]] = None,
    limit: Optional[int] = None,
    save: bool = True,
    batch: bool = True,
    combine: bool = True,
) -> Dict[str, pd.DataFrame]:
    """
    Fetch stock OHLCV data for multiple tickers.

    Args:
        start: Start date for historical data.
        end: End date for historical data.
        tickers: List of tickers to fetch (defaults to DEFAULT_TICKERS).
        limit: Max number of tickers to fetch (None = all).
        save: Save per-ticker CSV files.
        batch: Use batch download (faster).
        combine: Save one combined CSV file with all tickers.

    Returns:
        dict mapping ticker -> DataFrame
    """
    cfg = load_config(None)
    raw_dir = Path(cfg["paths"]["raw"])
    ensure_dir(raw_dir)

    if tickers is None:
        tickers = DEFAULT_TICKERS
    if limit is not None:
        tickers = tickers[:limit]

    results: Dict[str, pd.DataFrame] = {}
    log.info("📊 Ingesting %d tickers", len(tickers))

    if _HAS_YF and batch and len(tickers) > 1:
        # Try batch fetch first
        try:
            log.info("⬇️ Batch fetching %d tickers (%s → %s)", len(tickers), start, end)
            data = yf.download(tickers, start=start, end=end, group_by="ticker", auto_adjust=False, progress=False)
        except Exception as e:
            log.warning("⚠️ Batch fetch failed: %s", e)
            data = None
    else:
        data = None

    for t in tickers:
        try:
            if data is not None and t in data:
                df = data[t].dropna()
                if df.empty:
                    raise ValueError("Empty batch result.")
            elif _HAS_YF:
                log.info("▶ Fetching %s individually", t)
                df = yf.download(t, start=start, end=end, progress=False)
                if df.empty:
                    raise ValueError("Empty individual result.")
            else:
                # Dummy data fallback
                idx = pd.date_range(start=start, end=end, freq="D")
                df = pd.DataFrame({
                    "Open": [100 + i * 0.5 for i in range(len(idx))],
                    "High": [100 + i * 0.6 for i in range(len(idx))],
                    "Low": [100 + i * 0.4 for i in range(len(idx))],
                    "Close": [100 + i * 0.5 for i in range(len(idx))],
                    "Volume": [100000 + i * 10 for i in range(len(idx))],
                }, index=idx)

            if save:
                out = raw_dir / f"{t}.csv"
                df.to_csv(out)
                log.info("💾 Saved %s -> %s (%d rows)", t, out, len(df))

            results[t] = df

        except Exception as e:
            log.error("❌ Failed to fetch %s: %s (using dummy)", t, e)
            idx = pd.date_range(start=start, periods=1)
            df = pd.DataFrame(
                {"Open": [100.0], "High": [101.0], "Low": [99.0], "Close": [100.0], "Volume": [100000]},
                index=idx,
            )
            if save:
                (raw_dir / f"{t}.csv").write_text(df.to_csv(index=True))
            results[t] = df

    if combine and results:
        combined = pd.concat([df.assign(Ticker=t) for t, df in results.items()])
        combined.to_csv(raw_dir / "stocks_all.csv")
        log.info("💾 Saved combined dataset (%d rows)", len(combined))

    log.info("🏁 Ingestion finished (%d tickers)", len(results))
    return results


if __name__ == "__main__":
    out = fetch_all_stocks(start="2024-01-01", end="2024-01-10", limit=3)
    for k, v in out.items():
        print(k, len(v))
