"""Tests for the COVID-19 analysis (run: python -m pytest tests -q)."""
import pandas as pd
import pytest

from src.data_loader import load_data, CONTINENTS
from src import analysis


@pytest.fixture(scope="module")
def df():
    return load_data()


def test_shape_and_columns(df):
    assert len(df) > 200000
    assert {"date", "location", "new_cases", "total_cases", "continent"}.issubset(df.columns)


def test_only_real_countries(df):
    """Aggregates (World, continents) must be filtered out by the merge."""
    assert "World" not in set(df["location"])
    assert "Africa" not in set(df["location"])
    assert set(df["continent"].unique()) <= set(CONTINENTS)


def test_no_negative_daily_counts(df):
    assert (df["new_cases"] >= 0).all()
    assert (df["new_deaths"] >= 0).all()


def test_date_range(df):
    assert df["date"].min() == pd.Timestamp("2020-01-22")
    assert df["date"].max() == pd.Timestamp("2023-03-09")


def test_world_cumulative_close_to_known_totals(df):
    world = analysis.world_daily(df)
    last = world.iloc[-1]
    # JHU/OWID final tallies: ~676M cases, ~6.88M deaths
    assert last["cumulative_cases"] == pytest.approx(676_467_356, rel=0.02)
    assert last["cumulative_deaths"] == pytest.approx(6_881_575, rel=0.02)


def test_top_cases_monotonic(df):
    tops = analysis.top_countries(df, "cases", 15)
    assert len(tops) == 15
    assert tops["cases"].is_monotonic_decreasing
    assert tops.iloc[0]["location"] == "United States"


def test_country_totals_population_present(df):
    t = analysis.country_totals(df)
    assert t["population"].notna().all()
    assert (t["cases"] > 0).all()
    # North Korea's official tally (1 case) rounds to 0 per million - real quirk
    assert (t["cases_per_million"] >= 0).all()
    assert (t["cases_per_million"] > 0).sum() >= len(t) - 2


def test_cfr_bounds(df):
    cfr = analysis.cfr_table(df, min_cases=10000)
    assert ((cfr["cfr_pct"] > 0) & (cfr["cfr_pct"] < 20)).all()


def test_continent_shares_sum_to_100(df):
    cont = analysis.continent_totals(df)
    assert len(cont) == 6
    assert cont["case_share_pct"].sum() == pytest.approx(100.0, abs=0.5)


def test_monthly_matrix_shape(df):
    m = analysis.monthly_matrix(df, 15)
    assert m.shape[0] == 15
    assert m.shape[1] == 39  # Jan 2020 - Mar 2023
