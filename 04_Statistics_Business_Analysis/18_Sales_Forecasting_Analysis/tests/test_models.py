"""Tests for the forecasting analysis (run: python -m pytest tests -q)."""
import numpy as np
import pandas as pd
import pytest

from src.data_loader import load_monthly
from src import models


@pytest.fixture(scope="module")
def series():
    return load_monthly()


def test_series_is_contiguous(series):
    assert len(series) == 48
    expected = pd.period_range(series.index.min(), series.index.max(), freq="M")
    assert list(series.index) == list(expected)


def test_split_is_time_ordered(series):
    train, val, test = models.split(series)
    assert len(train) == 36 and len(val) == 6 and len(test) == 6
    assert train.index.max() < val.index.min() < val.index.max() < test.index.min()


def test_metrics_perfect_forecast_is_zero():
    y = np.array([10.0, 20.0, 30.0])
    m = models.metrics(y, y)
    assert m["MAE"] == 0 and m["RMSE"] == 0 and m["MAPE"] == 0


def test_metrics_known_error():
    m = models.metrics([100, 100], [90, 110])
    assert m["MAE"] == 10.0
    assert m["RMSE"] == pytest.approx(10.0)
    assert m["MAPE"] == pytest.approx(10.0)


def test_naive_repeats_last_value(series):
    train, _, _ = models.split(series)
    pred = models.naive(train, 4)
    assert len(pred) == 4
    assert np.all(pred == train.iloc[-1])


def test_seasonal_naive_uses_last_year(series):
    train, _, _ = models.split(series)
    pred = models.seasonal_naive(train, 12)
    assert np.allclose(pred[:12], train.iloc[-12:].values)


def test_models_produce_horizon_length(series):
    train, val, _ = models.split(series)
    for name in ("Holt-Winters (multiplicative)", "Random forest (lags)"):
        pred = models.MODELS[name](train, len(val))
        assert len(pred) == len(val), name


def test_evaluate_covers_all_models(series):
    train, val, _ = models.split(series)
    table = models.evaluate(train, val)
    assert len(table) == len(models.MODELS)
    assert set(["model", "MAE", "RMSE", "MAPE"]).issubset(table.columns)
