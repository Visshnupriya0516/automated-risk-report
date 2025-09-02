import pandas as pd
import numpy as np
from src import risk_metrics as rm


def test_calculate_var_and_cvar():
    """Check that VaR and CVaR behave correctly."""
    np.random.seed(0)
    returns = pd.Series(np.random.normal(0, 0.01, 500))

    var = rm.calculate_var(returns, 0.95)
    cvar = rm.calculate_cvar(returns, 0.95)

    assert isinstance(var, float)
    assert isinstance(cvar, float)
    # VaR should be negative in a normal distribution centered at 0
    assert var < 0
    # CVaR should be <= VaR (more extreme losses)
    assert cvar <= var


def test_compute_max_drawdown():
    """Check that max drawdown is computed correctly."""
    returns = pd.Series([0.1, -0.05, -0.2, 0.05, 0.1])
    dd = rm.compute_max_drawdown(returns)

    assert isinstance(dd, float)
    assert dd <= 0
    # A drawdown of -20% should exist in this series
    assert dd <= -0.2


def test_compute_metrics_outputs_and_saves(tmp_path, monkeypatch):
    """Check that compute_metrics produces all metrics and saves CSVs."""
    np.random.seed(42)
    returns = pd.DataFrame({
        "AAPL": np.random.normal(0, 0.01, 200),
        "MSFT": np.random.normal(0, 0.012, 200)
    })

    # Redirect config paths to tmp_path
    monkeypatch.setattr(rm, "load_config", lambda _: {"paths": {"processed": str(tmp_path)}})

    metrics = rm.compute_metrics(returns, window=20)

    # Check that all expected metrics exist
    for key in ["volatility", "mean_return", "sharpe", "sortino", "var_95", "max_drawdown"]:
        assert key in metrics
        assert isinstance(metrics[key], pd.DataFrame)

    # Check that risk summary file was created
    summary_file = tmp_path / "risk_summary_latest.csv"
    assert summary_file.exists()

    summary_df = pd.read_csv(summary_file, index_col=0)
    assert not summary_df.empty
    assert "volatility" in summary_df.columns
    assert "sharpe" in summary_df.columns
