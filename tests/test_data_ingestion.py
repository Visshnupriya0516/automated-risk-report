import pandas as pd
import pytest
from unittest.mock import patch
from src import data_ingestion as di


@pytest.fixture
def sample_tickers():
    return ["AAPL", "MSFT", "GOOG"]


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "Date": pd.date_range(start="2023-01-01", periods=3, freq="D"),
        "Adj Close": [100, 101, 102],
        "Open": [99, 100, 101],
        "High": [101, 102, 103],
        "Low": [98, 99, 100],
        "Close": [100, 101, 102],
        "Volume": [1000, 1100, 1200],
    })


def test_get_all_tickers(monkeypatch):
    """Ensure get_all_tickers merges sources and respects the limit."""
    monkeypatch.setattr(di.si, "tickers_nasdaq", lambda: ["AAA", "BBB"])
    monkeypatch.setattr(di.si, "tickers_nyse", lambda: ["CCC"])
    monkeypatch.setattr(di.si, "tickers_other", lambda: ["DDD"])

    tickers = di.get_all_tickers(limit=2)

    assert isinstance(tickers, list)
    assert len(tickers) == 2
    assert all(t in ["AAA", "BBB", "CCC", "DDD"] for t in tickers)


@patch("yfinance.download")
def test_download_data_saves_and_returns(mock_yf_download, sample_tickers, sample_df, tmp_path, monkeypatch):
    """Ensure download_data saves CSV files and returns DataFrames."""
    mock_yf_download.return_value = sample_df.copy()
    monkeypatch.setattr(di, "RAW_DIR", tmp_path)  # redirect to temp folder

    result = di.download_data(sample_tickers, start="2023-01-01")

    assert isinstance(result, dict)
    for ticker in sample_tickers:
        assert ticker in result
        file_path = tmp_path / f"{ticker}.csv"
        assert file_path.exists()
        df = pd.read_csv(file_path)
        assert "Adj Close" in df.columns


@patch("yfinance.download")
def test_download_data_handles_empty(mock_yf_download, sample_tickers, tmp_path, monkeypatch):
    """Ensure download_data skips tickers with empty data."""
    mock_yf_download.return_value = pd.DataFrame()  # empty data
    monkeypatch.setattr(di, "RAW_DIR", tmp_path)

    result = di.download_data(sample_tickers, start="2023-01-01")

    assert isinstance(result, dict)
    assert all(len(df) == 0 for df in result.values())
