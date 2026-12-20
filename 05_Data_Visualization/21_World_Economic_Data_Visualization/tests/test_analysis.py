"""Tests for the World Bank analysis (run: python -m pytest tests -q)."""
import pandas as pd
import pytest

from src.data_loader import load_countries, load_indicator, latest_values, INDICATORS
from src import analysis


def test_countries_exclude_aggregates():
    cty = load_countries()
    assert len(cty) > 200
    assert "Aggregates" not in set(cty["region"])
    assert "World" not in set(cty["name"])
    assert cty["region"].str.strip().eq(cty["region"]).all()  # names trimmed


def test_all_indicators_load():
    for name in INDICATORS:
        df = load_indicator(name)
        assert len(df) > 1000
        assert df["year"].between(2000, 2024).all()
        assert set(df["region"].unique()) <= set(load_countries()["region"])


def test_latest_values_one_row_per_country():
    g = latest_values("gdp_usd")
    assert g["iso3"].is_unique
    assert g["gdp_usd"].is_monotonic_decreasing
    assert g.iloc[0]["country"] == "United States"


def test_top_gdp_is_sorted():
    top = analysis.top_gdp(15)
    assert len(top) == 15
    assert top["gdp_usd"].is_monotonic_decreasing


def test_region_shares_sum_to_100():
    reg = analysis.region_share()
    assert reg["share_pct"].sum() == pytest.approx(100.0, abs=0.5)
    assert len(reg) >= 6


def test_growth_series_major_economies():
    wide = analysis.growth_series(["USA", "CHN", "IND"])
    assert wide.shape[1] == 3
    assert wide.notna().sum().min() > 20
    # 2020: US and India shrank; China still grew slightly
    assert wide.loc[2020, "United States"] < 0
    assert wide.loc[2020, "India"] < 0


def test_gdp_per_capita_sane():
    pc = analysis.gdp_per_capita()
    assert pc["gdp_per_capita"].notna().all()
    assert pc["gdp_per_capita"].min() > 0
    # Luxembourg-style ordering: small rich countries on top
    assert pc.iloc[0]["gdp_per_capita"] > 60000


def test_cagr_frame_finite():
    c = analysis.cagr_frame()
    assert c["cagr_pct"].notna().all()
    assert (c["cagr_pct"] > -100).all() and (c["cagr_pct"] < 60).all()


def test_inflation_heatmap_shape():
    import numpy as np
    m = analysis.inflation_heatmap(20)
    assert m.shape[0] == 20
    assert np.nanmin(m.to_numpy()) >= -30
    assert np.nanmax(m.to_numpy()) <= 30


def test_unemployment_for_top_economies():
    une = analysis.unemployment_latest(15)
    top_gdp = set(analysis.top_gdp(15)["iso3"])
    assert set(une["iso3"]) <= top_gdp
    assert len(une) >= 10
