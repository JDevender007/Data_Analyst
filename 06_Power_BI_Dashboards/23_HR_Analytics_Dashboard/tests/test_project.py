"""Tests for the HR Analytics Dashboard Power BI project.

Covers three layers:
1. the source dataset (row counts, attrition totals, dimension cardinality),
2. the TMDL semantic model (structure, partitions, measures, relationships),
3. the PBIR report (schemas, field bindings, canvas layout).

Run from the project root:
    python -m pytest tests -q
"""

from __future__ import annotations

import json

import pytest

from src import analysis
from src.data_loader import CONSTANT_COLUMNS, load_employees, summarise_dimensions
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
def employees():
    return load_employees()


def test_dataset_shape(employees):
    assert employees.shape == (1470, 36)  # 35 source columns + derived `left`


def test_attrition_totals(employees):
    """Totals must match the published IBM HR attrition extract."""
    assert int(employees["left"].sum()) == 237
    assert float(employees["left"].mean()) == pytest.approx(0.16122448979591837, abs=1e-9)
    assert int((employees["Attrition"] == "No").sum()) == 1233


def test_department_counts(employees):
    counts = employees["Department"].value_counts().to_dict()
    assert counts == {"Research & Development": 961, "Sales": 446, "Human Resources": 63}


def test_no_nulls_or_duplicate_keys(employees):
    assert int(employees.isna().sum().sum()) == 0
    assert int(employees["EmployeeNumber"].duplicated().sum()) == 0
    dims = summarise_dimensions(employees)
    assert dims["employees"] == 1470
    assert dims["job_roles"] == 9


def test_constant_columns_are_constant(employees):
    """Documents why EmployeeCount/Over18/StandardHours are dropped in the model."""
    for col in CONSTANT_COLUMNS:
        assert employees[col].nunique() == 1, f"{col} is not constant"


def test_kpi_consistency(employees):
    """The KPI bundle must be internally consistent with the raw data."""
    kpis = analysis.core_kpis(employees)
    assert kpis["headcount"] == 1470
    assert kpis["attrition_count"] == 237
    assert kpis["attrition_rate"] == pytest.approx(237 / 1470, abs=1e-9)
    assert kpis["avg_monthly_income"] == pytest.approx(6502.93, abs=0.01)
    assert kpis["overtime_share"] == pytest.approx(416 / 1470, abs=1e-9)
    by_dept = analysis.attrition_by(employees, "Department")
    assert int(by_dept["headcount"].sum()) == 1470
    assert int(by_dept["attrition_count"].sum()) == 237
    assert by_dept.iloc[0]["Department"] == "Sales"


# --------------------------------------------------------- TMDL semantics ---

@pytest.fixture(scope="module")
def tables():
    return parse_tables()


def test_model_refs_match_table_files(tables):
    refs = parse_model_refs()
    assert sorted(refs) == sorted(tables) == ["Department", "Employee", "JobRole"]


def test_expected_schema_shape(tables):
    assert len(tables["Employee"].columns) == 32
    assert len(tables["Employee"].measures) == 8
    assert len(tables["Department"].columns) == 2
    assert len(tables["JobRole"].columns) == 3
    assert [c.name for c in tables["Employee"].columns if c.is_key] == ["Employee Number"]
    assert [c.name for c in tables["Department"].columns if c.is_key] == ["Department"]
    assert [c.name for c in tables["JobRole"].columns if c.is_key] == ["Job Role"]
    hidden = {c.name for c in tables["Employee"].columns if c.is_hidden}
    assert hidden == {"Department", "Job Role"}  # FKs hidden from the report


def test_constant_columns_are_dropped(tables):
    names = {c.name for c in tables["Employee"].columns}
    assert not names & set(CONSTANT_COLUMNS)


def test_all_tables_have_m_partitions(tables):
    for name, table in tables.items():
        assert table.has_partition, f"{name} has no partition"
        assert table.partition_kind == "m", f"{name} partition kind {table.partition_kind}"


def test_measures_have_dax_and_format_strings(tables):
    measures = {m.name: m for m in tables["Employee"].measures}
    assert {"Headcount", "Attrition Count", "Attrition Rate", "Avg Monthly Income",
            "Avg Age", "Avg Tenure", "Overtime Share", "Avg Job Satisfaction"} <= set(measures)
    assert measures["Headcount"].dax == "COUNTROWS ( Employee )"
    assert measures["Attrition Count"].dax == 'COUNTIFS ( Employee[Attrition], "Yes" )'
    assert measures["Attrition Rate"].dax == "DIVIDE ( [Attrition Count], [Headcount] )"
    assert measures["Attrition Rate"].format_string == "0.0%"
    for measure in measures.values():
        assert measure.format_string, f"{measure.name} has no formatString"
        assert measure.display_folder, f"{measure.name} has no displayFolder"


def test_relationships_resolve_to_model_fields(tables):
    rels = parse_relationships()
    assert len(rels) == 2
    fields = model_field_index(tables)
    pairs = {(r.from_table, r.from_column, r.to_table, r.to_column) for r in rels}
    assert pairs == {
        ("Employee", "Department", "Department", "Department"),
        ("Employee", "Job Role", "JobRole", "Job Role"),
    }
    for rel in rels:
        assert (rel.from_table, rel.from_column) in fields
        assert (rel.to_table, rel.to_column) in fields


def test_source_parameter_and_partitions_reference_it():
    """Every M partition must load through the DataPath parameter expression."""
    expression_text = (MODEL_DIR / "definition" / "expressions.tmdl").read_text(encoding="utf-8")
    assert 'expression DataPath = "' in expression_text
    assert "IsParameterQuery=true" in expression_text
    assert "ibm_hr_attrition.csv" in expression_text
    for tmdl in (MODEL_DIR / "definition" / "tables").glob("*.tmdl"):
        text = tmdl.read_text(encoding="utf-8")
        assert "File.Contents(DataPath" in text, f"{tmdl.name} ignores DataPath"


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
    pbip = json.loads((REPORT_DIR.parent / "HRAnalytics.pbip").read_text(encoding="utf-8"))
    assert pbip["artifacts"][0]["report"]["path"] == "HRAnalytics.Report"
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
    assert page_name == "HR Dashboard"
    assert len(visuals) == 10
    assert not unbound_fields(parse_tables(), visuals)
    assert not out_of_bounds(visuals)
    assert not overlaps(visuals)


def test_expected_visual_types(report):
    _, visuals = report
    types = sorted(v.visual_type for v in visuals)
    assert types == sorted(["textbox", "card", "card", "card", "card",
                            "clusteredBarChart", "clusteredBarChart",
                            "tableEx", "donutChart", "slicer"])
    kpis = {v.name for v in visuals if v.visual_type == "card"}
    assert kpis == {"kpi-headcount", "kpi-attrition-rate",
                    "kpi-avg-income", "kpi-avg-tenure"}


def test_full_project_validation_summary():
    summary = validate_project()
    assert summary["tables"] == {
        "Employee": {"columns": 32, "measures": 8},
        "Department": {"columns": 2, "measures": 0},
        "JobRole": {"columns": 3, "measures": 0},
    }
    assert summary["relationships"] == 2
    assert summary["visuals"] == 10
    assert summary["field_bindings"] == 15
