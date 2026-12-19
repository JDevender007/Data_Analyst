"""Tests for the A/B testing analysis (run: python -m pytest tests -q)."""
import pytest

from src.data_loader import load_data, CONTROL, TREATMENT
from src import analysis, stats


@pytest.fixture(scope="module")
def df():
    return load_data()


def test_two_groups_only(df):
    assert set(df["version"].unique()) == {CONTROL, TREATMENT}


def test_rates_match_manual_counts(df):
    res = stats.two_proportion_test(df, "retention_7")
    manual = df.groupby("version")["retention_7"].mean()
    assert res["control_rate"] == pytest.approx(manual[CONTROL], abs=1e-4)
    assert res["treatment_rate"] == pytest.approx(manual[TREATMENT], abs=1e-4)


def test_p_value_in_range(df):
    for metric in ("retention_1", "retention_7"):
        res = stats.two_proportion_test(df, metric)
        assert 0 <= res["p_value"] <= 1


def test_ci_contains_point_estimate(df):
    res = stats.two_proportion_test(df, "retention_7")
    lo, hi = res["ci95_diff_pp"]
    assert lo <= res["absolute_diff_pp"] <= hi


def test_ci_brackets_zero_when_not_significant(df):
    res = stats.two_proportion_test(df, "retention_1")
    lo, hi = res["ci95_diff_pp"]
    if not res["significant"]:
        assert lo <= 0 <= hi


def test_srm_counts_add_up(df):
    srm = stats.srm_check(df)
    assert srm["control_n"] + srm["treatment_n"] == len(df)
    assert 0 <= srm["p_value"] <= 1


def test_power_analysis_reasonable(df):
    power = stats.power_analysis(df, "retention_7")
    assert power["n_per_arm"] > 1000
    assert 0 < power["achieved_power_for_observed"] <= 1


def test_retention_bands_cover_all_players(df):
    bands = analysis.retention_by_rounds_band(df)
    assert bands["players"].sum() == len(df)
