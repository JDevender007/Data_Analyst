"""Test suite for Project 25 - Marketing Analytics Dashboard.

Three layers, like the project docs promise:
  * data:    pinned totals from the UCI extract (any drift fails)
  * model:   TMDL structure, measures and the Month sort order
  * report:  PBIR page, visual bindings, canvas layout
"""

import json
import re
from pathlib import Path

import pandas as pd
import pytest

from src import analysis
from src.data_loader import (PAGE_VALUE_BANDS, build_model, load_months,
                             load_sessions, load_traffic_types, load_visitor_types,
                             month_key)
from src.model_validator import validate_all, validate_report

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "raw" / "online_shoppers_intention.csv"
MODEL_DIR = ROOT / "MarketingAnalytics.SemanticModel" / "definition"
REPORT_DIR = ROOT / "MarketingAnalytics.Report" / "definition"
PAGE_DIR = REPORT_DIR / "pages" / "c7b2e9d4-3f61-4a08-b5e2-9d7c1f4a6e83"


@pytest.fixture(scope="module")
def model():
    return build_model()


@pytest.fixture(scope="module")
def sessions(model):
    return model["Session"]


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(RAW)


# ------------------------------------------------------------------ dataset --
def test_raw_dataset_shape_and_no_nulls(raw):
    assert raw.shape == (12330, 18)
    assert int(raw.isna().sum().sum()) == 0


def test_duplicate_rows_retained(raw):
    # Documented decision: keep them, UCI defines no de-duplication rule.
    assert int(raw.duplicated().sum()) == 125


def test_fact_table_shape(sessions):
    assert sessions.shape == (12330, 22)
    assert sessions["Session Key"].is_monotonic_increasing
    assert sessions["Session Key"].nunique() == 12330


def test_conversions_pinned(sessions):
    assert int(sessions["Converted"].sum()) == 1908


def test_conversion_rate_pinned(sessions):
    kpis = analysis.core_kpis(sessions)
    assert kpis["conversion_rate"] == pytest.approx(0.15474452554744525, rel=1e-12)


def test_engagement_means_pinned(sessions):
    kpis = analysis.core_kpis(sessions)
    assert kpis["avg_page_value"] == pytest.approx(5.889257862693593, rel=1e-12)
    assert kpis["avg_bounce_rate"] == pytest.approx(0.02219138047072182, rel=1e-12)
    assert kpis["avg_exit_rate"] == pytest.approx(0.04307279776650446, rel=1e-12)


def test_pages_per_session_pinned(sessions):
    kpis = analysis.core_kpis(sessions)
    assert kpis["pages_per_session"] == pytest.approx(34.55020275750203, rel=1e-12)


def test_total_pages_is_the_sum_of_the_three_page_counts(sessions):
    expected = sessions["Administrative"] + sessions["Informational"] + sessions["Product Related"]
    assert (sessions["Total Pages"] == expected).all()


def test_converted_is_binary(raw, sessions):
    assert set(sessions["Converted"].unique()) == {0, 1}
    assert int(sessions["Converted"].sum()) == int(raw["Revenue"].astype(bool).sum())


def test_month_key_normalised(sessions):
    keys = set(sessions["Month Key"])
    assert "June" not in keys
    assert keys == {"Feb", "Mar", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"}
    assert month_key(pd.Series(["June", "May"])).tolist() == ["Jun", "May"]


def test_page_value_bands_cover_every_session(sessions):
    bands = analysis.page_value_bands(sessions)
    assert list(bands["Page Value Band"].astype(str)) == PAGE_VALUE_BANDS
    assert int(bands["sessions"].sum()) == 12330
    assert int(bands["conversions"].sum()) == 1908


# --------------------------------------------------------------- dimensions --
def test_month_dimension():
    months = load_months()
    assert months.shape == (12, 4)
    assert months["Month Index"].is_monotonic_increasing
    assert set(months["Quarter"]) == {"Q1", "Q2", "Q3", "Q4"}


def test_visitor_dimension():
    visitors = load_visitor_types()
    assert visitors.shape == (3, 2)
    assert set(visitors["Visitor Type Key"]) == {"Returning_Visitor", "New_Visitor", "Other"}


def test_traffic_dimension():
    traffic = load_traffic_types()
    assert traffic.shape == (20, 2)
    assert traffic["Traffic Type Key"].tolist() == list(range(1, 21))


# --------------------------------------------------------------------- cuts --
def test_month_volume_pins(model):
    m = analysis.month_summary(model["Session"], model["Month"]).set_index("Month Key")
    assert int(m.loc["May", "sessions"]) == 3364
    assert int(m.loc["Nov", "sessions"]) == 2998
    assert int(m.loc["Dec", "sessions"]) == 1727


def test_november_peak_rate(model):
    m = analysis.month_summary(model["Session"], model["Month"]).set_index("Month Key")
    assert m.loc["Nov", "conversion_rate"] == pytest.approx(0.253502, rel=1e-4)


def test_february_trough_rate(model):
    m = analysis.month_summary(model["Session"], model["Month"]).set_index("Month Key")
    assert m.loc["Feb", "conversion_rate"] == pytest.approx(0.016304, rel=1e-4)


def test_month_summary_is_in_calendar_order(model):
    m = analysis.month_summary(model["Session"], model["Month"])
    assert m["Month Index"].is_monotonic_increasing


def test_visitor_rates(model):
    v = analysis.visitor_summary(model["Session"], model["VisitorType"]).set_index("Visitor Type Key")
    assert v.loc["New_Visitor", "conversion_rate"] == pytest.approx(0.249115, rel=1e-4)
    assert v.loc["Returning_Visitor", "conversion_rate"] == pytest.approx(0.139323, rel=1e-4)
    # new visitors convert at nearly twice the returning rate
    assert v.loc["New_Visitor", "conversion_rate"] > 1.7 * v.loc["Returning_Visitor", "conversion_rate"]


def test_busiest_traffic_source(model):
    t = analysis.traffic_summary(model["Session"], model["TrafficType"])
    top = t.iloc[0]
    assert int(top["Traffic Type Key"]) == 2
    assert int(top["sessions"]) == 3913
    assert top["conversion_rate"] == pytest.approx(0.216458, rel=1e-4)


def test_page_value_band_extremes(sessions):
    b = analysis.page_value_bands(sessions).set_index("Page Value Band")
    assert int(b.loc["0 (no value)", "sessions"]) == 9600
    assert int(b.loc["0 (no value)", "conversions"]) == 370
    assert int(b.loc["100+", "sessions"]) == 82
    assert int(b.loc["100+", "conversions"]) == 71


def test_value_concentration(sessions):
    c = analysis.page_value_concentration(sessions)
    assert c["valuable_session_share"] == pytest.approx(0.221411, rel=1e-4)
    assert c["valuable_conversion_share"] == pytest.approx(0.806080, rel=1e-4)


def test_exit_rate_is_monotone_against_conversion(sessions):
    e = analysis.exit_rate_summary(sessions)
    rates = e["conversion_rate"].tolist()
    assert all(a > b for a, b in zip(rates, rates[1:]))


def test_depth_is_monotone_against_conversion(sessions):
    d = analysis.depth_summary(sessions)
    rates = d["conversion_rate"].tolist()
    assert all(a < b for a, b in zip(rates, rates[1:]))


def test_weekend_rate(sessions):
    w = analysis.weekend_summary(sessions).set_index("Day")
    assert w.loc["Weekend", "conversion_rate"] == pytest.approx(0.173989, rel=1e-4)
    assert w.loc["Weekday", "conversion_rate"] == pytest.approx(0.148911, rel=1e-4)


# ----------------------------------------------------------------- semantics --
def _table(name: str) -> str:
    return (MODEL_DIR / "tables" / f"{name}.tmdl").read_text(encoding="utf-8")


def test_model_declares_four_tables():
    model = (MODEL_DIR / "model.tmdl").read_text(encoding="utf-8")
    refs = set(re.findall(r"^\tref table (\S+)", model, re.M))
    assert refs == {"Session", "Month", "VisitorType", "TrafficType"}


def test_eight_measures_defined():
    body = _table("Session")
    measures = re.findall(r"^\tmeasure '([^']+)' =", body, re.M)
    assert len(measures) == 8
    assert "Conversion Rate" in measures and "Avg Page Value" in measures


def test_three_relationships():
    rels = (MODEL_DIR / "relationships.tmdl").read_text(encoding="utf-8")
    assert len(re.findall(r"^relationship ", rels, re.M)) == 3
    assert "Session.'Month Key'" in rels


def test_fact_has_22_columns():
    assert len(re.findall(r"^\tcolumn ", _table("Session"), re.M)) == 22


def test_month_name_sorted_by_month_index():
    body = _table("Month")
    assert re.search(r"column 'Month Name'\n\t\tdataType: string\n\t\tsortByColumn: 'Month Index'", body)


def test_conversion_rate_measure_uses_divide():
    body = _table("Session")
    assert re.search(r"measure 'Conversion Rate' =\n\t\t\tDIVIDE \( \[Conversions\], \[Sessions\] \)", body)


def test_sessions_measure_counts_rows():
    body = _table("Session")
    assert re.search(r"measure 'Sessions' =\n\t\t\tCOUNTROWS \( Session \)", body)


# -------------------------------------------------------------------- report --
def test_single_page():
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    assert pages["pageOrder"] == ["c7b2e9d4-3f61-4a08-b5e2-9d7c1f4a6e83"]


def test_page_canvas_size():
    page = json.loads((PAGE_DIR / "page.json").read_text(encoding="utf-8"))
    assert (page["width"], page["height"]) == (1280, 720)
    assert page["displayName"] == "Marketing Dashboard"


def test_ten_visuals():
    assert len(list((PAGE_DIR / "visuals").iterdir())) == 10


def test_every_binding_resolves_to_the_model():
    summary = validate_report()
    assert summary["visuals"] == 10
    assert summary["bindings"] == 23


def test_visuals_stay_inside_the_canvas():
    page_w, page_h = 1280, 720
    for vdir in (PAGE_DIR / "visuals").iterdir():
        v = json.loads((vdir / "visual.json").read_text(encoding="utf-8"))
        pos = v["position"]
        assert pos["x"] >= 0 and pos["y"] >= 0
        assert pos["x"] + pos["width"] <= page_w
        assert pos["y"] + pos["height"] <= page_h


def test_title_banner_has_text_runs():
    v = json.loads((PAGE_DIR / "visuals" / "title-banner" / "visual.json").read_text(encoding="utf-8"))
    runs = v["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"]
    assert runs[0]["value"].startswith("Online Shopper Behaviour")
    assert any("12,330 sessions" in r["value"] for r in runs)


def test_pbip_entry_files_point_at_real_folders():
    pbip = json.loads((REPORT_DIR.parent.parent / "MarketingAnalytics.pbip").read_text(encoding="utf-8"))
    assert pbip["artifacts"][0]["report"]["path"] == "MarketingAnalytics.Report"
    pbir = json.loads((REPORT_DIR.parent / "definition.pbir").read_text(encoding="utf-8"))
    # byPath is relative to the report folder (where definition.pbir lives)
    target = (REPORT_DIR.parent / pbir["datasetReference"]["byPath"]["path"]).resolve()
    assert target.is_dir()
    assert (target / "definition.pbism").is_file()


def test_validate_all_passes():
    result = validate_all()
    assert result["model"]["tables"] == 4
    assert result["model"]["measures"] == 8
    assert result["report"]["pages"] == 1
