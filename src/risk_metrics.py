# src/risk_metrics.py
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict
from .utils import log, load_config, ensure_dir, save_dataframe_csv


def compute_max_drawdown(returns: pd.Series) -> float:
    """Compute max drawdown for a single return series."""
    cum_returns = (1 + returns).cumprod()
    rolling_max = cum_returns.cummax()
    drawdown = (cum_returns - rolling_max) / rolling_max
    return drawdown.min()


def calculate_var(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical Value at Risk (VaR)."""
    return np.percentile(returns.dropna(), (1 - confidence) * 100)


def calculate_cvar(returns: pd.Series, confidence: float = 0.95) -> float:
    """Conditional Value at Risk (CVaR)."""
    var = calculate_var(returns, confidence)
    return returns[returns <= var].mean()


def compute_metrics(returns: pd.DataFrame, window: int = 20) -> Dict[str, pd.DataFrame]:
    """
    Compute rolling risk metrics (volatility, mean return, Sharpe, Sortino, VaR, Max Drawdown).

    Args:
        returns: wide returns DataFrame (columns = tickers)
        window: rolling window size

    Returns:
        dict of metric_name -> DataFrame
    """
    if returns is None or returns.empty:
        log.warning("⚠️ Empty returns passed to compute_metrics")
        return {}

    metrics = {}

    # Rolling risk measures
    vol = returns.rolling(window=window).std() * np.sqrt(252)
    mean = returns.rolling(window=window).mean() * 252
    sharpe = mean / vol.replace(0, np.nan)

    downside = returns.where(returns < 0, 0)
    sortino = mean / (downside.rolling(window).std() * np.sqrt(252))

    var_95 = returns.rolling(window=window).quantile(0.05)

    metrics["volatility"] = vol
    metrics["mean_return"] = mean
    metrics["sharpe"] = sharpe
    metrics["sortino"] = sortino
    metrics["var_95"] = var_95

    # Max drawdown (static, not rolling)
    maxdd = returns.apply(compute_max_drawdown)
    metrics["max_drawdown"] = pd.DataFrame(maxdd, columns=["max_drawdown"]).T

    # Save CSV summaries (latest snapshot)
    cfg = load_config(None)
    proc_dir = Path(cfg["paths"]["processed"])
    ensure_dir(proc_dir)

    latest_summary = {}
    for name, df in metrics.items():
        try:
            if isinstance(df, pd.DataFrame):
                if df.shape[0] > 1:  # time series metric
                    last = df.iloc[-1].sort_values(ascending=False)
                else:  # summary row (max drawdown)
                    last = df.iloc[0]
            else:
                continue
            latest_summary[name] = last
            save_dataframe_csv(last, proc_dir / f"{name}_latest.csv")
        except Exception as e:
            log.error("❌ Error saving metric %s: %s", name, e)

    # Combined risk summary
    summary_df = pd.DataFrame(latest_summary)
    save_dataframe_csv(summary_df, proc_dir / "risk_summary_latest.csv")

    log.info("✅ Metrics computed: %s", ", ".join(metrics.keys()))
    return metrics
