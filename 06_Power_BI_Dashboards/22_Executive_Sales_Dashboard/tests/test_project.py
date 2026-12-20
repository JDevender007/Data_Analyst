"""Tests for the Executive Sales Dashboard Power BI project.

Covers three layers:
1. the source dataset (row counts, headline totals, dimension cardinality),
2. the TMDL semantic model (structure, partitions, measures, relationships),
3. the PBIR report (schemas, field bindings, canvas layout).

Run from the project root:
    python -m pytest tests -q
"""

from __future__ import annotations

import json

import pytest

from src import analysis
from src.data_loader import load_orders, summarise_dimensions
from src.model_validator import (
    MODEL_DIR,
    REPORT_DIR,
    model_field_index,
    overlaps,
    out_of_bounds,
    parse_model_refs,
    parse_relationships,
    parse_report,
    parse_tables,
    unbound_fields,
    validate_project,
)


# ---------------------------------------------------------------- dataset ---

@pytest.fixture(scope="module")
def orders():
    return load_orders()


def test_dataset_shape(orders):
    assert orders.shape == (9994, 21)


def test_headline_totals(orders):
    """Totals must match the published Sample Superstore figures."""
    assert round(float(orders["Sales"].sum()), 2) == 2_297_200.86
    assert round(float(orders["Profit"].sum()), 2) == 286_397.02
    assert int(orders["Order ID"].nunique()) == 5_009
    assert int(orders["Quantity"].sum()) == 37_873


def test_date_range(orders):
    assert orders["Order Date"].min().strftime("%Y-%m-%d") == "2014-01-03"
    assert orders["Order Date"].max().strftime("%Y-%m-%d") == "2017-12-30"


def test_dimension_cardinality(orders):
    dims = summarise_dimensions(orders)
    assert dims["categories"] == 3
    assert dims["sub_categories"] == 17
    assert dims["regions"] == 4
    assert dims["segments"] == 3
    assert dims["customers"] == 793


def test_kpi_consistency(orders):
    """The KPI bundle must be internally consistent with the raw data."""
    kpis = analysis.core_kpis(orders)
    assert kpis["profit_margin_pct"] == pytest.approx(
        kpis["total_profit"] / kpis["total_sales"], abs=1e-6
    )
    assert kpis["avg_order_value"] == pytest.approx(
        kpis["total_sales"] / kpis["total_orders"], abs=0.01
    )
    yearly = analysis.sales_by_year(orders)
    assert yearly["total_sales"].sum() == pytest.approx(kpis["total_sales"], abs=0.5)
    assert yearly.iloc[-1]["yoy_growth_pct"] == pytest.approx(0.2036, abs=0.001)


# --------------------------------------------------------- TMDL semantics ---

@pytest.fixture(scope="module")
def tables():
    return parse_tables()


def test_model_refs_match_table_files(tables):
    refs = parse_model_refs()
    assert sorted(refs) == sorted(tables) == ["Customer", "Date", "Orders", "Product"]


def test_expected_schema_shape(tables):
    assert len(tables["Orders"].columns) == 21
    assert len(tables["Orders"].measures) == 9
    assert len(tables["Date"].columns) == 7
    assert len(tables["Customer"].columns) == 3
    assert len(tables["Product"].columns) == 4
    assert [c.name for c in tables["Orders"].columns if c.is_key] == []
    assert [c.name for c in tables["Customer"].columns if c.is_key] == ["Customer ID"]
    assert [c.name for c in tables["Product"].columns if c.is_key] == ["Product ID"]
    assert [c.name for c in tables["Date"].columns if c.is_key] == ["Date"]


def test_all_tables_have_m_partitions(tables):
    for name, table in tables.items():
        assert table.has_partition, f"{name} has no partition"
        assert table.partition_kind == "m", f"{name} partition kind {table.partition_kind}"


def test_measures_have_dax_and_format_strings(tables):
    measures = {m.name: m for m in tables["Orders"].measures}
    assert {"Total Sales", "Total Profit", "Total Orders", "Profit Margin %",
            "Avg Order Value", "Avg Discount", "Sales Last Year",
            "YoY Growth %", "Total Quantity"} <= set(measures)
    assert measures["Total Sales"].dax == "SUM ( Orders[Sales] )"
    assert measures["Profit Margin %"].dax == "DIVIDE ( [Total Profit], [Total Sales] )"
    assert measures["Profit Margin %"].format_string == "0.0%"
    for measure in measures.values():
        assert measure.format_string, f"{measure.name} has no formatString"
        assert measure.display_folder, f"{measure.name} has no displayFolder"


def test_relationships_resolve_to_model_fields(tables):
    rels = parse_relationships()
    assert len(rels) == 3
    fields = model_field_index(tables)
    pairs = {(r.from_table, r.from_column, r.to_table, r.to_column) for r in rels}
    assert pairs == {
        ("Orders", "Order Date", "Date", "Date"),
        ("Orders", "Customer ID", "Customer", "Customer ID"),
        ("Orders", "Product ID", "Product", "Product ID"),
    }
    for rel in rels:
        assert (rel.from_table, rel.from_column) in fields
        assert (rel.to_table, rel.to_column) in fields


def test_source_parameter_and_partitions_reference_it():
    """Every M partition must load through the DataPath parameter expression."""
    expression_text = (MODEL_DIR / "definition" / "expressions.tmdl").read_text(encoding="utf-8")
    assert 'expression DataPath = "' in expression_text
    assert "IsParameterQuery=true" in expression_text
    for tmdl in (MODEL_DIR / "definition" / "tables").glob("*.tmdl"):
        text = tmdl.read_text(encoding="utf-8")
        assert "Excel.Contents(DataPath" in text, f"{tmdl.name} ignores DataPath"


def test_tmdl_files_use_tab_indentation():
    """TMDL nests with tabs; a space-indented line means the structure is wrong."""
    for tmdl in MODEL_DIR.rglob("*.tmdl"):
        text = tmdl.read_text(encoding="utf-8")
        for line in text.split("\n"):
            assert not line.startswith("    "), (
                f"{tmdl.name}: space-indented line {line!r} (TMDL requires tabs)"
            )


# ------------------------------------------------------------ PBIR report ---

@pytest.fixture(scope="module")
def report():
    page_name, visuals = parse_report()
    return page_name, visuals


def test_pbip_entry_files_point_at_real_folders():
    pbip = json.loads((REPORT_DIR.parent / "ExecutiveSales.pbip").read_text(encoding="utf-8"))
    assert pbip["artifacts"][0]["report"]["path"] == "ExecutiveSales.Report"
    pbir = json.loads((REPORT_DIR / "definition.pbir").read_text(encoding="utf-8"))
    # byPath is relative to the report folder, not the project root
    target = (REPORT_DIR / pbir["datasetReference"]["byPath"]["path"]).resolve()
    assert target.is_dir()
    assert (target / "definition.pbism").is_file()


def test_report_schemas_and_theme_present():
    report_json = json.loads((REPORT_DIR / "definition" / "report.json").read_text(encoding="utf-8"))
    assert report_json["$schema"].endswith("/report/3.2.0/schema.json")
    assert report_json["themeCollection"]["baseTheme"]["name"]
    theme_file = (REPORT_DIR / "StaticResources" / "SharedResources" / "BaseThemes"
                  / f"{report_json['themeCollection']['baseTheme']['name']}.json")
    assert theme_file.is_file()
    version = json.loads((REPORT_DIR / "definition" / "version.json").read_text(encoding="utf-8"))
    assert version["version"] == "2.0.0"


def test_report_layout_and_bindings(report):
    page_name, visuals = report
    assert page_name == "Executive Dashboard"
    assert len(visuals) == 10
    assert not unbound_fields(parse_tables(), visuals)
    assert not out_of_bounds(visuals)
    assert not overlaps(visuals)


def test_expected_visual_types(report):
    _, visuals = report
    types = sorted(v.visual_type for v in visuals)
    assert types == sorted(["textbox", "card", "card", "card", "card", "lineChart",
                            "clusteredBarChart", "tableEx", "donutChart", "slicer"])
    kpis = {v.name for v in visuals if v.visual_type == "card"}
    assert kpis == {"kpi-total-sales", "kpi-total-profit",
                    "kpi-profit-margin", "kpi-total-orders"}


def test_full_project_validation_summary():
    summary = validate_project()
    assert summary["tables"] == {
        "Orders": {"columns": 21, "measures": 9},
        "Date": {"columns": 7, "measures": 0},
        "Customer": {"columns": 3, "measures": 0},
        "Product": {"columns": 4, "measures": 0},
    }
    assert summary["relationships"] == 3
    assert summary["visuals"] == 10
    assert summary["field_bindings"] == 16
