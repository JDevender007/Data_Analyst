"""Tests for the behaviour analysis pipeline (run: python -m pytest tests -q)."""
import pandas as pd
import pytest

from src.data_loader import load_raw
from src.data_cleaning import clean_orders
from src import analysis


@pytest.fixture(scope="module")
def data():
    raw = load_raw()
    orders, log = clean_orders(raw)
    customers = analysis.customer_table(orders)
    rfm = analysis.rfm_scores(customers)
    return orders, customers, rfm, log


def test_cleaning_preserves_revenue(data):
    orders, customers, _, _ = data
    # summing order_value by order, then by customer, must not change the total
    assert customers["monetary"].sum() == pytest.approx(orders["order_value"].sum(), rel=1e-9)


def test_customer_ids_are_unique(data):
    _, customers, _, _ = data
    assert customers["customer_unique_id"].is_unique


def test_every_customer_has_orders(data):
    _, customers, _, _ = data
    assert (customers["orders"] >= 1).all()


def test_rfm_scores_within_range(data):
    _, _, rfm, _ = data
    for col in ("r", "f", "m"):
        assert rfm[col].between(1, 5).all(), col


def test_segments_cover_all_customers(data):
    _, customers, rfm, _ = data
    assert len(rfm) == len(customers)
    assert rfm["segment"].notna().all()
    assert len(rfm["segment"].unique()) >= 3


def test_recency_is_non_negative(data):
    _, customers, _, _ = data
    assert (customers["recency_days"] >= 0).all()


def test_cleaning_log_totals(data):
    _, _, _, log = data
    assert log["clean_rows"] > 0
    assert log["raw_rows"] >= log["clean_rows"]
