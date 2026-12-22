"""Test suite for Project 26 - Supply Chain Dashboard.

Three layers, like the project docs promise:
  * data:    pinned totals from the DataCo extract (any drift fails)
  * model:   TMDL structure, measures and the Date sort order
  * report:  PBIR page, visual bindings, canvas layout
"""

import json
import re
from pathlib import Path

import pandas as pd
import pytest

from src import analysis
from src.data_loader import (build_model, load_date, load_order_lines,
                             load_region, load_shipping_modes)
from src.model_validator import validate_all, validate_report

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "raw" / "dataCo_supply_chain_curated.csv"
MODEL_DIR = ROOT / "SupplyChain.SemanticModel" / "definition"
REPORT_DIR = ROOT / "SupplyChain.Report" / "definition"
PAGE_DIR = REPORT_DIR / "pages" / "a3e7c1f9-5b28-4d64-9e07-2f8a6c3b5d91"


@pytest.fixture(scope="module")
def model():
    return build_model()


@pytest.fixture(scope="module")
def lines(model):
    return model["OrderLine"]


@pytest.fixture(scope="module")
def raw():
    return pd.read_csv(RAW)


# ------------------------------------------------------------------ dataset --
def test_curated_dataset_shape(raw):
    assert raw.shape == (180519, 19)
    assert list(raw.columns[:4]) == ["Order Id", "Order Line Id", "Order Date", "Shipping Date"]


def test_fact_table_shape(lines):
    assert lines.shape == (180519, 15)
    assert lines["Order Line Id"].nunique() == 180519


def test_orders_pinned(lines):
    assert int(lines["Order Id"].nunique()) == 65752


def test_sales_and_profit_pinned(lines):
    kpis = analysis.core_kpis(lines)
    assert kpis["total_sales"] == pytest.approx(36784735.12623, rel=1e-12)
    assert kpis["total_profit"] == pytest.approx(3966902.97, rel=1e-9)
    assert kpis["profit_margin"] == pytest.approx(0.1078410094944881, rel=1e-12)


def test_late_delivery_rate_pinned(lines):
    kpis = analysis.core_kpis(lines)
    assert kpis["late_delivery_rate"] == pytest.approx(0.5482913155955883, rel=1e-12)


def test_shipping_day_means_pinned(lines):
    kpis = analysis.core_kpis(lines)
    assert kpis["avg_shipping_days"] == pytest.approx(3.4976539865609713, rel=1e-12)
    assert kpis["avg_delay_days"] == pytest.approx(0.5658074773292561, rel=1e-12)


def test_order_date_key_is_yyyymmdd(lines):
    key = lines["Order Date Key"]
    assert key.min() == 20150101
    assert key.max() == 20180131
    assert (key // 10000).isin([2015, 2016, 2017, 2018]).all()


# --------------------------------------------------------------- dimensions --
def test_date_dimension():
    date = load_date()
    assert date.shape == (1133, 7)
    assert date["Date"].min() == pd.Timestamp("2015-01-01")
    assert date["Date"].max() == pd.Timestamp("2018-02-06")
    assert date["Date Key"].is_unique
    assert set(date["Quarter"]) == {"Q1", "Q2", "Q3", "Q4"}


def test_product_dimension(model):
    product = model["Product"]
    assert product.shape == (118, 4)
    assert product["Product Key"].is_unique
    assert product["Department"].nunique() == 11


def test_region_dimension(model):
    region = model["Region"]
    assert region.shape == (23, 2)
    assert region["Market"].nunique() == 5


def test_shipping_mode_dimension(model):
    modes = model["ShippingMode"].set_index("Shipping Mode Key")
    assert len(modes) == 4
    assert modes.loc["Same Day", "Scheduled Days"] == 0
    assert modes.loc["First Class", "Scheduled Days"] == 1
    assert modes.loc["Second Class", "Scheduled Days"] == 2
    assert modes.loc["Standard Class", "Scheduled Days"] == 4


# ------------------------------------------------------ referential integrity --
def test_every_fact_key_resolves(model):
    lines = model["OrderLine"]
    assert set(lines["Product Key"]) <= set(model["Product"]["Product Key"])
    assert set(lines["Region Key"]) <= set(model["Region"]["Region Key"])
    assert set(lines["Shipping Mode Key"]) <= set(model["ShippingMode"]["Shipping Mode Key"])
    assert set(lines["Order Date Key"]) <= set(model["Date"]["Date Key"])


# --------------------------------------------------------------------- cuts --
def test_shipping_paradox_pinned(model):
    s = analysis.shipping_summary(model["OrderLine"], model["ShippingMode"]).set_index("Shipping Mode Key")
    assert s.loc["First Class", "late_rate"] == pytest.approx(0.953225, rel=1e-4)
    assert s.loc["Standard Class", "late_rate"] == pytest.approx(0.380717, rel=1e-4)
    # faster mode = worse late rate
    assert s.loc["First Class", "late_rate"] > s.loc["Standard Class", "late_rate"] * 2


def test_shipping_delay_direction(model):
    s = analysis.shipping_summary(model["OrderLine"], model["ShippingMode"]).set_index("Shipping Mode Key")
    assert s.loc["First Class", "avg_delay_days"] == pytest.approx(1.0, abs=1e-9)
    assert s.loc["Standard Class", "avg_delay_days"] == pytest.approx(-0.004093, rel=1e-3)
    assert s.loc["Second Class", "avg_delay_days"] == pytest.approx(1.990828, rel=1e-5)


def test_late_rate_is_flat_across_markets(model):
    spread = analysis.late_rate_spread(model["OrderLine"], model["Region"])
    assert spread["spread_pp"] < 1.0
    assert spread["min"] == pytest.approx(0.543552, rel=1e-4)
    assert spread["max"] == pytest.approx(0.552078, rel=1e-4)


def test_market_sales_pinned(model):
    m = analysis.market_summary(model["OrderLine"], model["Region"]).set_index("Market")
    assert m.loc["Europe", "total_sales"] == pytest.approx(10872396.83, rel=1e-6)
    assert m.loc["Africa", "total_sales"] == pytest.approx(2294452.93, rel=1e-6)
    assert m.index[0] == "Europe"  # sorted by sales desc


def test_profit_distribution_pinned(model):
    d = analysis.profit_distribution(model["OrderLine"])
    assert d["loss_lines"] == 33784
    assert d["loss_line_share"] == pytest.approx(0.18714927514555255, rel=1e-12)
    assert d["loss_amount"] == pytest.approx(-3883547.35, rel=1e-8)
    assert d["gross_profit"] == pytest.approx(7850450.32, rel=1e-8)
    assert d["net_profit"] == pytest.approx(3966902.97, rel=1e-9)


def test_delivery_status_mix_pinned(model):
    s = analysis.delivery_status_mix(model["OrderLine"]).set_index("Delivery Status")
    assert int(s.loc["Late delivery", "order_lines"]) == 98977
    assert int(s.loc["Advance shipping", "order_lines"]) == 41592
    assert int(s.loc["Shipping on time", "order_lines"]) == 32196
    assert int(s.loc["Shipping canceled", "order_lines"]) == 7754


def test_late_risk_equals_late_status(model):
    lines = model["OrderLine"]
    late_flag = lines["Late Delivery Risk"] == 1
    late_status = lines["Delivery Status"] == "Late delivery"
    assert (late_flag == late_status).all()


def test_year_summary_spans_four_years(model):
    y = analysis.year_summary(model["OrderLine"], model["Date"]).set_index("Year")
    assert list(y.index) == [2015, 2016, 2017, 2018]
    assert y.loc[2018, "total_sales"] < 1e6          # January only
    assert all(y.loc[[2015, 2016, 2017], "total_sales"] > 1e7)


def test_monthly_trend_has_37_months(model):
    t = analysis.monthly_trend(model["OrderLine"], model["Date"])
    assert len(t) == 37
    assert t["Year Month"].is_monotonic_increasing


def test_top_products_by_profit(model):
    top = analysis.top_products(model["OrderLine"], model["Product"], n=10)
    assert len(top) == 10
    assert top["total_profit"].is_monotonic_decreasing
    assert top.iloc[0]["total_profit"] == pytest.approx(756220.76, rel=1e-6)


# ----------------------------------------------------------------- semantics --
def _table(name: str) -> str:
    return (MODEL_DIR / "tables" / f"{name}.tmdl").read_text(encoding="utf-8")


def test_model_declares_five_tables():
    model = (MODEL_DIR / "model.tmdl").read_text(encoding="utf-8")
    refs = set(re.findall(r"^\tref table (\S+)", model, re.M))
    assert refs == {"OrderLine", "Date", "Product", "Region", "ShippingMode"}


def test_eight_measures_defined():
    measures = re.findall(r"^\tmeasure '([^']+)' =", _table("OrderLine"), re.M)
    assert len(measures) == 8
    assert "Late Delivery Rate" in measures and "Profit Margin" in measures


def test_four_relationships():
    rels = (MODEL_DIR / "relationships.tmdl").read_text(encoding="utf-8")
    assert len(re.findall(r"^relationship ", rels, re.M)) == 4
    assert "OrderLine.'Order Date Key'" in rels


def test_fact_has_15_columns():
    assert len(re.findall(r"^\tcolumn ", _table("OrderLine"), re.M)) == 15


def test_month_name_sorted_by_month():
    body = _table("Date")
    assert re.search(r"column 'Month Name'\n\t\tdataType: string\n\t\tsortByColumn: Month", body)


def test_profit_margin_measure_uses_divide():
    assert re.search(r"measure 'Profit Margin' =\n\t\t\tDIVIDE \( \[Total Profit\], \[Total Sales\] \)",
                     _table("OrderLine"))


def test_late_rate_measure_uses_divide():
    assert "DIVIDE ( SUM ( OrderLine[Late Delivery Risk] ), [Order Lines] )" in _table("OrderLine")


# -------------------------------------------------------------------- report --
def test_single_page():
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    assert pages["pageOrder"] == ["a3e7c1f9-5b28-4d64-9e07-2f8a6c3b5d91"]


def test_page_canvas_size():
    page = json.loads((PAGE_DIR / "page.json").read_text(encoding="utf-8"))
    assert (page["width"], page["height"]) == (1280, 720)
    assert page["displayName"] == "Supply Chain Dashboard"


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
    assert runs[0]["value"].startswith("Supply Chain Performance")
    assert any("180,519 order lines" in r["value"] for r in runs)


def test_pbip_entry_files_point_at_real_folders():
    pbip = json.loads((REPORT_DIR.parent.parent / "SupplyChain.pbip").read_text(encoding="utf-8"))
    assert pbip["artifacts"][0]["report"]["path"] == "SupplyChain.Report"
    pbir = json.loads((REPORT_DIR.parent / "definition.pbir").read_text(encoding="utf-8"))
    # byPath is relative to the report folder (where definition.pbir lives)
    target = (REPORT_DIR.parent / pbir["datasetReference"]["byPath"]["path"]).resolve()
    assert target.is_dir()
    assert (target / "definition.pbism").is_file()


def test_validate_all_passes():
    result = validate_all()
    assert result["model"]["tables"] == 5
    assert result["model"]["measures"] == 8
    assert result["report"]["pages"] == 1
