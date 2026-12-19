"""Tests for the retail sales analysis (run: python -m pytest tests -q)."""
import pytest

from src.data_loader import load_raw
from src import analysis


@pytest.fixture(scope="module")
def df():
    return load_raw()


def test_schema_and_dates(df):
    assert df["Order Date"].notna().all()
    assert (df["ship_days"] >= 0).all()


def test_totals_preserved_by_trend(df):
    monthly = analysis.monthly_trend(df)
    assert monthly["sales"].sum() == pytest.approx(df["Sales"].sum(), rel=1e-6)
    assert monthly["profit"].sum() == pytest.approx(df["Profit"].sum(), rel=1e-6)


def test_category_totals_match(df):
    cats = analysis.category_performance(df)
    assert cats["sales"].sum() == pytest.approx(df["Sales"].sum(), rel=1e-6)
    assert len(cats) == df["Category"].nunique()


def test_orders_count_consistent(df):
    assert analysis.key_metrics(df)["orders"] == df["Order ID"].nunique()


def test_discount_bands_cover_all_rows(df):
    disc = analysis.discount_impact(df)
    assert disc["rows"].sum() == len(df)


def test_margin_between_minus_100_and_100(df):
    m = analysis.key_metrics(df)["margin_pct"]
    assert -100 < m < 100


def test_subcategory_count(df):
    sub = analysis.subcategory_profit(df)
    assert len(sub) == df["Sub-Category"].nunique()
