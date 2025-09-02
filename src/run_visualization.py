# run_visualization.py
from pathlib import Path
import argparse
import pandas as pd
from src.utils import log, load_config, ensure_dir
from src.data_processing import process_data
from src.visualization import plot_metrics
from src.risk_metrics import compute_metrics
from src.report_generator import generate_report

def parse_args(argv=None):
    p = argparse.ArgumentParser("Visualization Runner")
    p.add_argument("--config", "-c", help="Path to config YAML/JSON")
    p.add_argument("--report", action="store_true", help="Also generate report")
    p.add_argument("--skip-process", action="store_true", help="Skip processing and load existing returns")
    return p.parse_args(argv)

def main(argv=None):
    args = parse_args(argv)
    cfg = load_config(args.config)

    if args.skip_process:
        log.info("Loading existing processed returns...")
        processed = process_data(save=False)  # assumes cached returns exist
    else:
        log.info("Processing fresh returns...")
        processed = process_data(save=True)

    returns = processed.get("returns") if processed else None
    if returns is None or returns.empty:
        log.error("No returns data available for visualization.")
        return 1

    # Generate plots & metrics
    log.info("Generating charts...")
    plot_metrics(returns, save=True)

    metrics = compute_metrics(returns)
    if args.report and metrics:
        generate_report(metrics, processed)

    log.info("Visualization run completed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
