# src/visualization.py
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.backends.backend_pdf import PdfPages

from .utils import log, ensure_dir, load_config, save_dataframe_csv

sns.set(style="whitegrid")


def plot_volatility(returns: pd.DataFrame):
    """Bar chart of top 20 volatile stocks."""
    if returns.empty:
        log.warning("No returns data provided for volatility plot.")
        return None, pd.Series(dtype=float)

    vol = returns.std() * np.sqrt(252)
    vol_sorted = vol.sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.barplot(x=vol_sorted.head(20).index, y=vol_sorted.head(20).values, ax=ax)
    ax.set_title("Top 20 Volatile S&P500 Stocks (Annualized)")
    ax.set_ylabel("Volatility")
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45)
    fig.tight_layout()
    return fig, vol


def plot_correlation(returns: pd.DataFrame):
    """Correlation heatmap of returns."""
    if returns.empty:
        log.warning("No returns data provided for correlation plot.")
        return None, pd.DataFrame()

    corr = returns.corr()

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, cmap="coolwarm", center=0, annot=False, ax=ax)
    ax.set_title("Returns Correlation Heatmap")
    fig.tight_layout()
    return fig, corr


def plot_metrics(
    returns: pd.DataFrame,
    metrics: dict | None = None,
    save: bool = True,
    show: bool = True
) -> dict:
    """
    Plot and save volatility, correlation, and summary metrics.

    Args:
        returns: DataFrame of stock returns
        metrics: dict of computed metrics (optional)
        save: whether to save outputs (PNG, CSV, PDF)
        show: whether to display plots interactively

    Returns:
        dict mapping artifact names → file paths
    """
    cfg = load_config(None)
    proc_dir = Path(cfg["paths"]["processed"])
    ensure_dir(proc_dir)

    outputs: dict[str, str] = {}

    # --- Volatility & correlation plots ---
    vol_chart, vol = plot_volatility(returns)
    corr_chart, corr = plot_correlation(returns)

    # --- Compute/fetch metrics ---
    if metrics is not None:
        mean_ret = metrics.get("mean_return", pd.DataFrame()).iloc[-1] if "mean_return" in metrics else pd.Series()
        sharpe = metrics.get("sharpe", pd.DataFrame()).iloc[-1] if "sharpe" in metrics else pd.Series()
        var_95 = metrics.get("var_95", pd.DataFrame()).iloc[-1] if "var_95" in metrics else pd.Series()
    else:
        mean_ret = returns.mean() * 252 if not returns.empty else pd.Series()
        sharpe = (mean_ret / vol) if not vol.empty else pd.Series()
        var_95 = returns.quantile(0.05) if not returns.empty else pd.Series()

    # --- Save CSVs ---
    if not vol.empty:
        path = proc_dir / "volatility_latest.csv"
        save_dataframe_csv(pd.DataFrame(vol, columns=["volatility"]), path)
        outputs["volatility_csv"] = str(path)

    if not mean_ret.empty:
        path = proc_dir / "mean_return_latest.csv"
        save_dataframe_csv(pd.DataFrame(mean_ret, columns=["mean_return"]), path)
        outputs["mean_return_csv"] = str(path)

    if not sharpe.empty:
        path = proc_dir / "sharpe_latest.csv"
        save_dataframe_csv(pd.DataFrame(sharpe, columns=["sharpe"]), path)
        outputs["sharpe_csv"] = str(path)

    if not var_95.empty:
        path = proc_dir / "var_95_latest.csv"
        save_dataframe_csv(pd.DataFrame(var_95, columns=["var_95"]), path)
        outputs["var95_csv"] = str(path)

    # --- Save charts ---
    if vol_chart:
        path = proc_dir / "volatility_top20.png"
        if save:
            vol_chart.savefig(path)
            outputs["volatility_png"] = str(path)
        if show:
            plt.show(block=False)
        plt.close(vol_chart)

    if corr_chart:
        path = proc_dir / "returns_correlation.png"
        if save:
            corr_chart.savefig(path)
            outputs["correlation_png"] = str(path)
        if show:
            plt.show(block=False)
        plt.close(corr_chart)

    # --- PDF report ---
    if save:
        pdf_path = proc_dir / "full_report.pdf"
        with PdfPages(pdf_path) as pdf:
            if vol_chart:
                pdf.savefig(vol_chart)
            if corr_chart:
                pdf.savefig(corr_chart)

            # Add summary table if available
            if not (vol.empty and mean_ret.empty and sharpe.empty and var_95.empty):
                table_data = pd.concat([vol, mean_ret, sharpe, var_95], axis=1)
                table_data.columns = ["Volatility", "Mean Return", "Sharpe", "VaR 95%"]

                fig, ax = plt.subplots(figsize=(8, 6))
                ax.axis("tight")
                ax.axis("off")
                table = ax.table(
                    cellText=table_data.round(4).values,
                    colLabels=table_data.columns,
                    rowLabels=table_data.index,
                    loc="center"
                )
                table.auto_set_font_size(False)
                table.set_fontsize(9)
                table.scale(1, 1.2)

                pdf.savefig(fig)
                if show:
                    plt.show(block=False)
                plt.close(fig)

        outputs["full_report_pdf"] = str(pdf_path)
        log.info("📄 Saved full PDF report: %s", pdf_path)

    log.info("✅ Metrics plotted and saved: %s", outputs)
    return outputs

def generate_charts(returns: pd.DataFrame, metrics: dict | None = None, save_pdf=True, show=False) -> dict:
    """Compatibility wrapper for main.py"""
    outputs = plot_metrics(returns, metrics, save=save_pdf)

    if show:
        # Keep plots open until user closes them
        plt.show(block=True)

    return outputs


if __name__ == "__main__":
    log.info("Run visualization as part of main pipeline, not standalone.")
