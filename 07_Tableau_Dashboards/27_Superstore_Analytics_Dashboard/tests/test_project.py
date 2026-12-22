"""Test suite for Project 27 - Superstore Analytics Dashboard (Tableau).

Three layers:
  * data:    pinned totals from the Superstore extract (any drift fails)
  * twb:     Tableau workbook structure, declared columns, zone integrity
  * toolkit: Tableau's own semantic + XSD validators (skipped if not installed)
"""

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from src import analysis
from src.data_loader import load_orders, summarise
from src.twb_validator import (EXPECTED_DASHBOARD, EXPECTED_SHEETS, SOURCE_BUILD,
                               WORKBOOK_VERSION, ValidationError,
                               csv_columns, validate_workbook)

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "raw" / "superstore.csv"
TWB = ROOT / "Tableau" / "Superstore.twb"
TWBX = ROOT / "Tableau" / "Superstore.twbx"
TOOLKIT = Path(r"D:\Toolkit\DataSkills\tableau-dashboards\skill\tableau-dashboard-creator\scripts")


@pytest.fixture(scope="module")
def df():
    return load_orders()


@pytest.fixture(scope="module")
def twb_root():
    return ET.parse(TWB).getroot()


# ------------------------------------------------------------------ dataset --
def test_dataset_shape(df):
    assert df.shape == (9994, 22)   # 21 source columns + derived Order Month
    assert df["Order ID"].nunique() == 5009


def test_dimension_cardinality(df):
    dims = summarise(df)
    assert dims["customers"] == 793
    assert dims["products"] == 1862
    assert dims["regions"] == 4
    assert dims["categories"] == 3
    assert dims["sub_categories"] == 17
    assert dims["segments"] == 3
    assert dims["months"] == 48
    assert str(df["Order Month"].min().date()) == "2014-01-01"
    assert str(df["Order Month"].max().date()) == "2017-12-01"


def test_headline_kpis(df):
    k = analysis.core_kpis(df)
    assert k["total_sales"] == pytest.approx(2297200.8603, rel=1e-12)
    assert k["total_profit"] == pytest.approx(286397.0217, rel=1e-9)
    assert k["profit_margin"] == pytest.approx(0.12467217240315605, rel=1e-12)
    assert k["avg_discount"] == pytest.approx(0.1562027216329798, rel=1e-12)
    assert k["loss_line_share"] == pytest.approx(0.18721232739643787, rel=1e-12)


def test_loss_concentration(df):
    d = analysis.loss_concentration(df)
    assert d["loss_lines"] == 1871
    assert d["loss_amount"] == pytest.approx(-156131.2857, rel=1e-8)
    assert d["gross_profit"] == pytest.approx(442528.3074, rel=1e-8)
    assert d["net_profit"] == pytest.approx(286397.0217, rel=1e-9)


def test_sales_by_category(df):
    d = analysis.sales_by_category(df).set_index("Category")
    assert d.loc["Technology", "total_sales"] == pytest.approx(836154.033, rel=1e-9)
    assert d.loc["Furniture", "profit_margin"] == pytest.approx(0.024867, rel=1e-4)
    assert d.loc["Technology", "profit_margin"] == pytest.approx(0.173957, rel=1e-4)
    assert d.index[0] == "Technology"  # sorted by sales desc


def test_profit_by_region(df):
    d = analysis.profit_by_region(df).set_index("Region")
    assert d.loc["West", "total_profit"] == pytest.approx(108418.4489, rel=1e-9)
    assert d.loc["Central", "profit_margin"] == pytest.approx(0.079216, rel=1e-4)
    assert list(d.index)[0] == "West"


def test_sales_by_segment(df):
    d = analysis.sales_by_segment(df).set_index("Segment")
    assert d.loc["Consumer", "total_sales"] == pytest.approx(1161401.345, rel=1e-12)
    assert d.loc["Consumer", "share"] == pytest.approx(0.5055723968553313, rel=1e-12)
    assert d["share"].sum() == pytest.approx(1.0, rel=1e-12)


def test_monthly_sales_series(df):
    d = analysis.monthly_sales(df)
    assert len(d) == 48
    assert d["Order Month"].is_monotonic_increasing
    assert d.iloc[0]["total_sales"] == pytest.approx(14236.895, rel=1e-9)
    assert d.iloc[-1]["total_sales"] == pytest.approx(83829.3188, rel=1e-9)


def test_subcategory_extremes(df):
    d = analysis.profit_by_subcategory(df)
    assert d.iloc[0]["Sub-Category"] == "Tables"
    assert d.iloc[0]["total_profit"] == pytest.approx(-17725.4811, rel=1e-8)
    assert d.iloc[-1]["Sub-Category"] == "Copiers"
    assert d.iloc[-1]["total_profit"] == pytest.approx(55617.8249, rel=1e-8)


def test_discount_bands_show_the_cliff(df):
    d = analysis.discount_bands(df).set_index("band")
    assert d.loc["0%", "profit_margin"] == pytest.approx(0.29505, rel=1e-4)
    assert d.loc["0%", "loss_share"] == 0.0
    assert d.loc["51%+", "profit_margin"] == pytest.approx(-1.191975, rel=1e-5)
    assert d.loc["51%+", "loss_share"] == 1.0
    # every band above 20% is loss-making at the margin level
    assert all(d.loc[b, "profit_margin"] < 0 for b in ["21-30%", "31-40%", "41-50%", "51%+"])


# ---------------------------------------------------------------------- TWB --
def test_workbook_identity(twb_root):
    assert twb_root.get("version") == WORKBOOK_VERSION
    assert twb_root.get("source-build") == SOURCE_BUILD


def test_five_worksheets(twb_root):
    names = {ws.get("name") for ws in twb_root.findall("./worksheets/worksheet")}
    assert names == EXPECTED_SHEETS


def test_dashboard_zones(twb_root):
    dash = twb_root.find("./dashboards/dashboard")
    assert dash.get("name") == EXPECTED_DASHBOARD
    zone_sheets = {z.get("name") for z in dash.iter("zone") if z.get("name")}
    assert zone_sheets == EXPECTED_SHEETS
    size = dash.find("size")
    assert (size.get("maxwidth"), size.get("maxheight")) == ("1280", "800")


def test_windows_cover_every_sheet(twb_root):
    wins = twb_root.findall("./windows/window")
    names = {w.get("name") for w in wins}
    assert names == EXPECTED_SHEETS | {EXPECTED_DASHBOARD}
    dash_win = twb_root.find("./windows/window[@class='dashboard']")
    assert dash_win.get("maximized") == "true"
    vps = {vp.get("name") for vp in dash_win.findall(".//viewpoint")}
    assert vps == EXPECTED_SHEETS


def test_connection_points_at_the_csv(twb_root):
    conn = twb_root.find(".//named-connection/connection")
    assert conn.get("class") == "textscan"
    assert conn.get("filename") == "superstore.csv"
    assert conn.get("directory") == "."


def test_csv_columns_declared_four_ways(twb_root):
    cols = csv_columns()
    assert len(cols) == 21
    ds = twb_root.find("./datasources/datasource")
    relation_cols = [c.get("name") for c in ds.findall("./connection/relation/columns/column")]
    assert relation_cols == cols
    graph_cols = [c.get("name") for c in ds.findall(".//object-graph//relation/columns/column")]
    assert graph_cols == cols
    meta_cols = [r.find("remote-name").text for r in
                 ds.findall(".//metadata-records/metadata-record[@class='column']")]
    assert meta_cols == cols


def test_no_extract_and_no_fcp_names(twb_root):
    xml = ET.tostring(twb_root, encoding="unicode")
    assert "<extract" not in xml
    assert "_.fcp." not in xml


def test_zone_ids_unique_and_zone_style_last(twb_root):
    dash = twb_root.find("./dashboards/dashboard")
    ids = [z.get("id") for z in dash.iter("zone") if z.get("id") is not None]
    assert len(ids) == len(set(ids))
    for zone in dash.iter("zone"):
        children = list(zone)
        styles = [i for i, c in enumerate(children) if c.tag == "zone-style"]
        if styles:
            assert styles[-1] == len(children) - 1


def test_lowercase_hex_colors(twb_root):
    for el in twb_root.iter():
        value = el.get("value", "")
        if value.startswith("#") and re.search(r"[A-F]", value):
            raise AssertionError(f"uppercase hex color {value}")


def test_no_dim_percentage_on_layout(twb_root):
    for layout in twb_root.iter("layout"):
        assert "dim-percentage" not in layout.attrib
        assert "measure-percentage" not in layout.attrib


def test_twbx_packages_workbook_and_csv():
    assert TWBX.is_file()
    with zipfile.ZipFile(TWBX) as zf:
        names = set(zf.namelist())
    assert "Superstore.twb" in names
    assert "superstore.csv" in names


def test_content_validator_passes():
    result = validate_workbook()
    assert result["worksheets"] == 5
    assert result["csv_columns"] == 21
    assert result["declared_in"] == 4


# ------------------------------------------------------------------ toolkit --
needs_toolkit = pytest.mark.skipif(not TOOLKIT.exists(),
                                   reason="Tableau toolkit validators not installed")


@needs_toolkit
def test_tableau_semantic_validator_passes():
    out = subprocess.run([sys.executable, str(TOOLKIT / "validate_twb.py"), str(TWB)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    combined = out.stdout + out.stderr
    assert "8/8 checks passed" in combined
    assert "ALL CHECKS PASSED" in combined


@needs_toolkit
def test_tableau_xsd_validator_only_known_note():
    out = subprocess.run([sys.executable, str(TOOLKIT / "validate_twb_xsd.py"), str(TWB)],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    combined = out.stdout + out.stderr
    # documented 2025.x pass criterion: at most the single explain-data error
    assert "1 errors" in combined
    line_errors = re.findall(r"Line \d+: (.+)", combined)
    assert len(line_errors) == 1
    assert "explain-data" in line_errors[0]
