import os
import pandas as pd
import pytest
from src import report_generator as rg


@pytest.fixture
def metrics():
    """Simulated metrics dictionary with volatility and other values."""
    return {
        "volatility": pd.DataFrame(
            {"AAPL": [0.25], "MSFT": [0.20]},
            index=pd.to_datetime(["2024-01-01"])
        ),
        "var": pd.DataFrame(
            {"AAPL": [-0.02], "MSFT": [-0.015]},
            index=pd.to_datetime(["2024-01-01"])
        ),
    }


@pytest.fixture
def processed():
    """Simulated processed returns."""
    return {
        "returns": pd.DataFrame(
            {
                "AAPL": [0.01, -0.005, 0.002],
                "MSFT": [0.008, -0.004, 0.003],
            },
            index=pd.date_range("2024-01-01", periods=3)
        )
    }


def test_generate_report_creates_files(metrics, processed, tmp_path, monkeypatch):
    """Ensure generate_report writes CSV and PNG outputs."""
    # Redirect reports path
    monkeypatch.setattr(rg, "load_config", lambda _: {"paths": {"reports": str(tmp_path)}})

    outputs = rg.generate_report(metrics, processed)

    # At least one CSV file should exist
    csvs = list(tmp_path.glob("*.csv"))
    assert len(csvs) > 0

    # PNG chart should exist if volatility is in metrics
    pngs = list(tmp_path.glob("*.png"))
    assert any("report_vol_top20" in str(p) for p in pngs)

    # Check outputs dictionary
    assert isinstance(outputs, dict)
    assert "vol_chart" in outputs
