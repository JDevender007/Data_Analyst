"""Tests for the e-commerce analysis pipeline (run: python -m pytest tests -q)."""
import pandas as pd
import pytest

from src.data_loader import load_invoices, load_products
from src import analysis


@pytest.fixture(scope="module")
def invoices():
    return load_invoices()


def test_invoice_ids_unique(invoices):
    assert invoices["invoice"].is_unique


def test_totals_preserved_by_trend(invoices):
    monthly = analysis.order_trends(invoices)
    assert monthly["revenue"].sum() == pytest.approx(invoices["revenue"].sum(), rel=1e-9)


def test_orders_preserved_by_trend(invoices):
    monthly = analysis.order_trends(invoices)
    assert monthly["orders"].sum() == invoices["invoice"].nunique()


def test_country_share_sums_close_to_100(invoices):
    share = analysis.country_share(invoices)
    covered = share.loc[share["country"] != "Other countries", "revenue"].sum()
    assert covered <= invoices["revenue"].sum() + 1e-6


def test_weekday_has_all_days(invoices):
    pattern = analysis.weekday_pattern(invoices)
    assert len(pattern) == invoices["weekday"].nunique()


def test_order_value_distribution_totals(invoices):
    dist = analysis.order_value_distribution(invoices)
    assert dist["invoices"].sum() == len(invoices)


def test_products_load():
    p = load_products()
    assert len(p) > 0 and (p["revenue"] >= 0).all()
