# src/main.py
from __future__ import annotations
import argparse
from typing import Optional, Dict
import pandas as pd
from src.utils import log, load_config
from .data_ingestion_sp500 import fetch_sp500_data
from .data_ingestion import fetch_all_stocks
from .data_processing import process_data
from .risk_metrics import compute_metrics
from .visualization import generate_charts
from .report_generator import generate_report


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Parse command-line arguments for the pipeline."""
    p = argparse.ArgumentParser("Automated Risk Report Pipeline")
    p.add_argument("--config", "-c", help="Path to config YAML/JSON")
    p.add_argument(
        "--steps", "-s",
        nargs="*",
        choices=["ingest", "process", "metrics", "visualize", "report"],
        help="Pipeline steps to run"
    )
    p.add_argument("--sp500", action="store_true", help="Run S&P500 batch ingestion")
    p.add_argument("--show-plots", action="store_true", help="Keep charts open after generation")  # 👈 NEW
    return p.parse_args(argv)



def main(argv: Optional[list[str]] = None) -> int:
    """Main entry point for the pipeline."""
    try:
        args = parse_args(argv)
        cfg = load_config(args.config) if args.config else load_config(None)
        steps = args.steps or ["ingest", "process", "metrics", "visualize", "report"]

        metrics: Optional[Dict[str, pd.DataFrame]] = None
        processed: Optional[pd.DataFrame] = None

        if "ingest" in steps:
            log.info("=== Step: Ingestion ===")
            if args.sp500:
                fetch_sp500_data(
                    start=cfg.get("start", "2024-01-01"),
                    end=cfg.get("end", "2024-12-31")
                )
            else:
                fetch_all_stocks(
                    start=cfg.get("start", "2024-01-01"),
                    end=cfg.get("end", "2024-01-10")
                )

        if "process" in steps:
            log.info("=== Step: Processing ===")
            processed = process_data(save=True)

        if "metrics" in steps:
            log.info("=== Step: Metrics ===")
            if processed is not None and not processed.empty:
                metrics = compute_metrics(processed)
            else:
                log.warning("No processed returns available for metrics.")

        if "visualize" in steps:
            log.info("=== Step: Visualization ===")
            if processed is not None and not processed.empty:
                generate_charts(processed, metrics, save_pdf=True, show=True)
            else:
                log.warning("Skipping visualization (no processed data).")

        if "report" in steps:
            log.info("=== Step: Report ===")
            if processed is not None and not processed.empty and metrics is not None:
                generate_report(metrics, processed)
            else:
                log.warning("Skipping report (missing metrics or processed data).")

        log.info("Pipeline finished successfully.")
        return 0

    except Exception as e:
        log.exception("Pipeline failed: %s", e)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
