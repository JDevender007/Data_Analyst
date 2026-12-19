"""Tests for the churn analysis (run: python -m pytest tests -q)."""
import pytest

from src.data_loader import load_data
from src import analysis, stats


@pytest.fixture(scope="module")
def df():
    return load_data()


def test_target_binary(df):
    assert set(df["Churn"].unique()) == {0, 1}


def test_churn_rate_matches_manual(df):
    k = analysis.key_metrics(df)
    assert k["churn_rate_pct"] == pytest.approx(100 * df["Churn"].mean(), abs=0.01)


def test_groups_cover_all_customers(df):
    for col in ("Contract", "InternetService", "PaymentMethod"):
        table = analysis.churn_by(df, col)
        assert table["customers"].sum() == len(df)
        assert table["churned"].sum() == df["Churn"].sum()


def test_chi_square_known_driver(df):
    res = stats.chi_square(df, "Contract")
    assert res["p_value"] < 0.05
    assert res["cramers_v"] > 0.1


def test_charges_test_direction(df):
    res = stats.charges_test(df)
    assert res["mean_churned"] > res["mean_stayed"]
    assert res["p_value"] < 0.05


def test_tenure_test_direction(df):
    res = stats.tenure_test(df)
    assert res["median_churned"] < res["median_stayed"]


def test_logistic_odds_positive(df):
    model = stats.logistic_model(df)
    assert (model["odds_ratio"] > 0).all()
    assert 0 <= model.attrs["pseudo_r2"] <= 1


def test_total_charges_quirk_counted(df):
    assert df.attrs["invalid_total_charges"] >= 0
    assert df["TotalCharges"].isna().sum() == df.attrs["invalid_total_charges"]
