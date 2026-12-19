"""Tests for the financial analysis (run: python -m pytest tests -q)."""
import numpy as np
import pytest

from src.data_loader import load_stock, load_all
from src import analysis


@pytest.fixture(scope="module")
def stocks():
    return load_all()


def test_dates_are_parsed(stocks):
    for df in stocks.values():
        assert df["date"].notna().all()
        assert df["date"].is_monotonic_increasing


def test_returns_match_pct_change(stocks):
    aapl = stocks["AAPL"]
    expected = aapl["close"].pct_change()
    assert np.allclose(aapl["daily_return"].fillna(0), expected.fillna(0))


def test_drawdown_non_positive(stocks):
    for df in stocks.values():
        assert (df["drawdown"] <= 1e-12).all()


def test_summary_bounds(stocks):
    s = analysis.summary(stocks["AAPL"])
    assert -100 < s["max_drawdown_pct"] <= 0
    assert s["trading_days"] == len(stocks["AAPL"])


def test_correlation_in_range(stocks):
    corr, merged = analysis.correlation(stocks["AAPL"], stocks["TSLA"])
    assert -1 <= corr["pearson_r"] <= 1
    assert corr["overlap_days"] == len(merged) > 0


def test_anomalies_are_extremes(stocks):
    aapl = stocks["AAPL"]
    anom = analysis.detect_anomalies(aapl)
    assert (anom["z_score"].abs() > 3).all()
    assert len(anom) < len(aapl)


def test_junk_row_removed():
    tsla = load_stock("TSLA")
    assert tsla["date"].notna().all()
    assert tsla.attrs["rows_dropped"] >= 1
