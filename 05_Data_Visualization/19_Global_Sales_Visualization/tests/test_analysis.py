"""Tests for the Global Sales analysis (run: python -m pytest tests -q)."""
import pandas as pd
import pytest

from src.data_loader import load_orders
from src import analysis


@pytest.fixture(scope="module")
def df():
    return load_orders()


def test_load_shape(df):
    assert len(df) == 51290
    assert df["Order Date"].is_monotonic_increasing


def test_period_is_2011_to_2014(df):
    analysis.validate_period(df)  # must not raise
    assert df["Order Date"].min() == pd.Timestamp("2011-01-01")
    assert df["Order Date"].max() == pd.Timestamp("2014-12-31")


def test_markets_cover_all_rows(df):
    m = analysis.by_market(df)
    assert m["orders"].sum() >= df["Order ID"].nunique() - 5  # customers reorder across markets
    assert set(m["Market"]) == {"APAC", "Africa", "Canada", "EMEA", "EU", "LATAM", "US"}


def test_market_sales_sums_to_total(df, ):
    m = analysis.by_market(df)
    assert m["sales"].sum() == pytest.approx(df["Sales"].sum(), rel=1e-9)


def test_top_countries_returns_requested_n(df):
    top = analysis.top_countries(df, 15)
    assert len(top) == 15
    assert top["sales"].is_monotonic_decreasing


def test_monthly_trend_has_48_months(df):
    monthly = analysis.monthly_trend(df)
    assert len(monthly) == 48
    assert monthly["sales"].sum() == pytest.approx(df["Sales"].sum(), rel=1e-9)


def test_yearly_growth_first_year_is_nan(df):
    monthly = analysis.monthly_trend(df)
    yearly = analysis.yearly_growth(monthly)
    assert len(yearly) == 4
    assert pd.isna(yearly.iloc[0]["yoy_pct"])
    assert yearly.iloc[1]["yoy_pct"] > 0  # growing business


def test_segment_shares_sum_to_100(df):
    seg = analysis.segment_split(df)
    assert seg["share_pct"].sum() == pytest.approx(100.0, abs=0.5)


def test_country_summary_rows(df):
    c = analysis.country_summary(df)
    assert len(c) == df["Country"].nunique()
    assert c.iloc[0]["sales"] >= c.iloc[-1]["sales"]
