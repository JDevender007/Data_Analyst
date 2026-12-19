"""Tests for the marketing campaign analysis (run: python -m pytest tests -q)."""
import pytest

from src.data_loader import load_raw
from src import analysis, stats


@pytest.fixture(scope="module")
def df():
    return load_raw()


def test_target_is_binary(df):
    assert set(df["subscribed"].unique()) == {0, 1}


def test_funnel_counts(df):
    f = analysis.overall_funnel(df)
    assert f["contacted"] == len(df)
    assert f["subscribed"] == df["subscribed"].sum()
    assert 0 < f["conversion_pct"] < 100


def test_conversion_by_sums(df):
    for col in ("contact", "poutcome"):
        table = analysis.conversion_by(df, col)
        assert table["customers"].sum() == len(df)
        assert table["converted"].sum() == df["subscribed"].sum()


def test_chi_square_known_factor(df):
    res = stats.chi_square(df, "poutcome")
    assert res["p_value"] < 0.05          # previous outcome is strongly related
    assert res["cramers_v"] > 0.1
    assert res["assumption_ok"]


def test_chi_square_bounds(df):
    res = stats.chi_square(df, "housing")
    assert 0 <= res["cramers_v"] <= 1
    assert 0 <= res["p_value"] <= 1


def test_duration_test_direction(df):
    res = stats.duration_test(df)
    assert res["mean_subscribed"] > res["mean_not"]
    assert res["p_value"] < 0.05


def test_monthly_covers_all_months(df):
    m = analysis.monthly_campaign(df)
    assert len(m) == df["month"].nunique()
