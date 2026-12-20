"""Tests for the Finance Analytics Dashboard Power BI project.

Covers three layers:
1. the source dataset (row counts, KPI totals, sector classification),
2. the TMDL semantic model (structure, measures, relationships, parameters),
3. the PBIR report (schemas, field bindings, canvas layout).

Run from the project root:
    python -m pytest tests -q
"""

from __future__ import annotations

import json

import pytest

from src import analysis, data_loader
from src.model_validator import (
    EXPECTED_BINDINGS,
    EXPECTED_MEASURES,
    EXPECTED_RELATIONSHIPS,
    EXPECTED_TABLES,
    EXPECTED_VISUALS,
    MODEL_DIR,
    REPORT_DIR,
    ValidationError,
    validate_model,
    validate_report,
)

# ---------------------------------------------------------------- dataset ---

FACT_ROWS = 6016
COMPANY_ROWS = 6019
TOTAL_REVENUE = 25_415_208_046_221
TOTAL_NET_INCOME = 2_310_491_089_988
AGG_MARGIN = 0.0909097846
MARGIN_N = 4258
MARGIN_MEDIAN = 0.0088664274
ROE_N = 5137
ROE_MEDIAN = 0.0509187196
DTA_N = 2938
DTA_MEDIAN = 0.2520682582
FCF_AGG = 1_926_161_990_570
REVENUE_NOTNA = 4682

SECTOR_COUNTS = {
    "FIN": 1480, "CHE": 834, "BIZ": 797, "TEC": 748, "CGR": 490,
    "UTL": 393, "MET": 386, "HLT": 251, "ENR": 233, "UNC": 171,
    "WHS": 124, "CON": 79, "AGR": 30,
}

TOP5_REVENUE = [
    ("AMAZON.COM, INC.", 716_924_000_000),
    ("Walmart Inc.", 680_985_000_000),
    ("UnitedHealth Group Incorporated", 447_567_000_000),
    ("Apple Inc.", 416_161_000_000),
    ("Alphabet Inc.", 402_836_000_000),
]


@pytest.fixture(scope="module")
def model():
    return data_loader.build_model()


@pytest.fixture(scope="module")
def financials(model):
    return model["Financials"]


@pytest.fixture(scope="module")
def companies(model):
    return model["Company"]


@pytest.fixture(scope="module")
def kpis(financials):
    return analysis.core_kpis(financials)


# ------------------------------------------------------- dataset behaviour ---

def test_fact_grain(financials):
    """One row per CIK: the pivot must not duplicate any company."""
    assert len(financials) == FACT_ROWS
    assert financials["Company Key"].nunique() == FACT_ROWS
    assert not financials["Company Key"].duplicated().any()


def test_company_dimension_shape(companies):
    assert len(companies) == COMPANY_ROWS
    assert companies["Company Key"].nunique() == COMPANY_ROWS
    assert [c for c in companies.columns if c == "Company Key"] == ["Company Key"]


def test_total_revenue_pinned(financials):
    assert int(financials["Revenue"].sum()) == TOTAL_REVENUE


def test_total_net_income_pinned(financials):
    assert int(financials["Net Income"].sum()) == TOTAL_NET_INCOME


def test_aggregate_margin_pinned(kpis):
    assert kpis["aggregate_net_margin"] == pytest.approx(AGG_MARGIN, abs=1e-9)


def test_median_margin_pinned(kpis, financials):
    revenue = financials["Revenue"]
    ni = financials["Net Income"]
    base = financials[revenue.notna() & (revenue != 0) & ni.notna()]
    assert len(base) == MARGIN_N
    assert kpis["median_net_margin"] == pytest.approx(MARGIN_MEDIAN, abs=1e-9)


def test_median_roe_pinned(kpis, financials):
    ni = financials["Net Income"]
    eq = financials["Stockholders Equity"]
    base = financials[ni.notna() & eq.notna() & (eq != 0)]
    assert len(base) == ROE_N
    assert kpis["median_return_on_equity"] == pytest.approx(ROE_MEDIAN, abs=1e-9)


def test_median_debt_to_assets_pinned(kpis, financials):
    debt = financials["Long Term Debt Total"]
    assets = financials["Total Assets"]
    base = financials[debt.notna() & assets.notna() & (assets != 0)]
    assert len(base) == DTA_N
    assert kpis["median_debt_to_assets"] == pytest.approx(DTA_MEDIAN, abs=1e-9)


def test_free_cash_flow_pinned(kpis):
    assert kpis["free_cash_flow"] == pytest.approx(FCF_AGG, abs=1.0)
    assert kpis["free_cash_flow"] == pytest.approx(
        kpis["operating_cash_flow_sum"] - kpis["capex_sum"], abs=1.0)


def test_revenue_coverage(financials):
    assert int(financials["Revenue"].notna().sum()) == REVENUE_NOTNA


def test_sector_counts_pinned(financials):
    counts = financials["Sector Code"].value_counts().to_dict()
    assert counts == SECTOR_COUNTS
    assert sum(counts.values()) == FACT_ROWS


def test_sector_mapping_is_total_and_deterministic():
    """Every SIC code maps to exactly one of the 13 sectors; nulls -> UNC."""
    assert data_loader.sector_code(None) == "UNC"
    assert data_loader.sector_code(float("nan")) == "UNC"
    assert data_loader.sector_code(1799) == "CON"  # major group 17 = construction
    assert data_loader.sector_code(6022) == "FIN"
    assert data_loader.sector_code(2834) == "CHE"
    assert data_loader.sector_code(3571) == "MET"
    assert data_loader.sector_code(7372) == "BIZ"
    assert data_loader.sector_code(5411) == "CGR"
    assert data_loader.sector_code(4911) == "UTL"
    assert data_loader.sector_code(1040) == "ENR"
    assert data_loader.sector_code(100) == "AGR"
    # SIC 1700 is construction (major group 17), not agriculture
    assert data_loader.sector_code(1700) == "CON"


def test_top_companies_pinned(financials, companies):
    top = analysis.top_companies(financials, companies, n=5)
    got = list(zip(top["Company Name"], top["Revenue"].astype("int64")))
    assert got == TOP5_REVENUE


def test_derived_ratios_blank_safe(financials):
    """Net Margin / ROE are NaN exactly where the denominator is 0 or missing."""
    rev = financials["Revenue"]
    mask = rev.isna() | (rev == 0) | financials["Net Income"].isna()
    assert financials.loc[mask, "Net Margin"].isna().all()
    assert financials.loc[~mask, "Net Margin"].notna().all()
    eq = financials["Stockholders Equity"]
    mask_roe = (financials["Net Income"].isna() | eq.isna() | (eq == 0))
    assert financials.loc[mask_roe, "Return on Equity"].isna().all()


def test_all_model_metrics_present_after_unit_filter():
    """Table.Pivot safety: the 14 pivoted metrics exist in the filtered source."""
    import pandas as pd
    long = pd.read_csv(
        data_loader.LONG_PATH, encoding="utf-8", encoding_errors="replace",
        low_memory=False)
    filtered = long[long["unit"].isin(data_loader.ALLOWED_UNITS)]
    present = set(filtered["metric"].unique())
    missing = [m for m in data_loader.METRICS if m not in present]
    assert missing == [], f"metrics missing after unit filter: {missing}"


def test_no_duplicate_cik_metric_pairs():
    """Guards the pivot: at most one value per (cik, metric) in the source."""
    import pandas as pd
    long = pd.read_csv(
        data_loader.LONG_PATH, encoding="utf-8", encoding_errors="replace",
        low_memory=False)
    filtered = long[long["unit"].isin(data_loader.ALLOWED_UNITS)
                    & long["metric"].isin(data_loader.METRICS)]
    dupes = filtered.duplicated(subset=["cik", "metric"]).sum()
    assert dupes == 0


# --------------------------------------------------------- TMDL semantics ---

def test_model_structure():
    summary = validate_model()
    assert summary["tables"] == len(EXPECTED_TABLES) == 3
    assert summary["measures"] == len(EXPECTED_MEASURES) == 8
    assert summary["relationships"] == EXPECTED_RELATIONSHIPS == 2
    assert summary["columns"] == {"Financials": 19, "Company": 9, "Sector": 3}


def test_expected_measure_names():
    text = (MODEL_DIR / "tables" / "Financials.tmdl").read_text(encoding="utf-8")
    for name in EXPECTED_MEASURES:
        assert f"measure '{name}' =" in text, f"missing measure {name!r}"


def test_measure_dax_expressions():
    text = (MODEL_DIR / "tables" / "Financials.tmdl").read_text(encoding="utf-8")
    assert "COUNTROWS ( Financials )" in text
    assert "SUM ( Financials[Revenue] )" in text
    assert "DIVIDE ( [Total Net Income], [Total Revenue] )" in text
    assert "MEDIANX ( FILTER ( Financials" in text
    assert "SUM ( Financials[Operating Cash Flow] ) - SUM ( Financials[Capex] )" in text


def test_both_path_parameters_exist():
    exprs = (MODEL_DIR / "expressions.tmdl").read_text(encoding="utf-8")
    assert 'expression DataPath = "' in exprs
    assert 'expression CompaniesPath = "' in exprs
    assert exprs.count("IsParameterQuery=true") == 2
    assert "fundamentals_FY2025_long.csv" in exprs
    assert "companies.csv" in exprs


def test_partitions_use_their_parameters():
    fin = (MODEL_DIR / "tables" / "Financials.tmdl").read_text(encoding="utf-8")
    comp = (MODEL_DIR / "tables" / "Company.tmdl").read_text(encoding="utf-8")
    sector = (MODEL_DIR / "tables" / "Sector.tmdl").read_text(encoding="utf-8")
    assert "File.Contents(DataPath" in fin
    assert "File.Contents(CompaniesPath" in comp
    assert "Table.FromRows" in sector  # sector dim is in-model, not a file
    assert "File.Contents" not in sector


def test_key_columns_and_hiding():
    fin = (MODEL_DIR / "tables" / "Financials.tmdl").read_text(encoding="utf-8")
    comp = (MODEL_DIR / "tables" / "Company.tmdl").read_text(encoding="utf-8")
    sec = (MODEL_DIR / "tables" / "Sector.tmdl").read_text(encoding="utf-8")
    # exactly one isKey per table
    for name, text in (("Financials", fin), ("Company", comp), ("Sector", sec)):
        assert text.count("\t\tisKey") == 1, f"{name} key count wrong"
    # FK columns are hidden on the fact table
    assert fin.count("\t\tisHidden") == 2  # Company Key + Sector Code


def test_relationships_resolve_to_columns():
    rels = (MODEL_DIR / "relationships.tmdl").read_text(encoding="utf-8")
    assert "fromColumn: Financials.'Company Key'" in rels
    assert "toColumn: Company.'Company Key'" in rels
    assert "fromColumn: Financials.'Sector Code'" in rels
    assert "toColumn: Sector.'Sector Code'" in rels


def test_tmdl_files_use_tab_indentation():
    """TMDL nests with tabs; a space-indented line means the structure is wrong."""
    for tmdl in MODEL_DIR.rglob("*.tmdl"):
        text = tmdl.read_text(encoding="utf-8")
        for line in text.split("\n"):
            assert not line.startswith("    "), (
                f"{tmdl.name}: space-indented line {line!r} (TMDL requires tabs)"
            )


# ------------------------------------------------------------ PBIR report ---

def test_pbip_entry_files_point_at_real_folders():
    pbip = json.loads((REPORT_DIR.parent.parent / "FinanceAnalytics.pbip")
                      .read_text(encoding="utf-8"))
    assert pbip["artifacts"][0]["report"]["path"] == "FinanceAnalytics.Report"
    pbir = json.loads((REPORT_DIR.parent / "definition.pbir").read_text(encoding="utf-8"))
    target = (REPORT_DIR.parent / pbir["datasetReference"]["byPath"]["path"]).resolve()
    assert target.is_dir()
    assert (target / "definition.pbism").is_file()


def test_report_schemas_and_theme_present():
    report_json = json.loads((REPORT_DIR / "report.json")
                             .read_text(encoding="utf-8"))
    assert report_json["$schema"].endswith("/report/3.2.0/schema.json")
    assert report_json["themeCollection"]["baseTheme"]["name"] == "CY26SU04"
    theme_file = (REPORT_DIR.parent / "StaticResources" / "SharedResources"
                  / "BaseThemes" / "CY26SU04.json")
    assert theme_file.is_file()
    version = json.loads((REPORT_DIR / "version.json").read_text(encoding="utf-8"))
    assert version["version"] == "2.0.0"


def test_report_structure_and_bindings():
    summary = validate_report()
    assert summary["pages"] == 1
    assert summary["visuals"] == EXPECTED_VISUALS == 10
    assert summary["bindings"] == EXPECTED_BINDINGS == 23


def test_report_page_display_name():
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    page_id = pages["pageOrder"][0]
    page = json.loads((REPORT_DIR / "pages" / page_id / "page.json")
                      .read_text(encoding="utf-8"))
    assert page["displayName"] == "Finance Dashboard"
    assert (page["width"], page["height"]) == (1280, 720)


def test_expected_visual_types():
    visuals = {}
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    for page_id in pages["pageOrder"]:
        vdir = REPORT_DIR / "pages" / page_id / "visuals"
        for v in sorted(vdir.iterdir()):
            if v.is_dir():
                j = json.loads((v / "visual.json").read_text(encoding="utf-8"))
                visuals[v.name] = j["visual"]["visualType"]
    assert sorted(visuals.values()) == sorted([
        "textbox", "card", "card", "card", "card",
        "clusteredColumnChart", "clusteredBarChart",
        "tableEx", "donutChart", "slicer"])
    assert visuals["title-banner"] == "textbox"
    assert visuals["table-top-companies"] == "tableEx"
    assert visuals["slicer-sector"] == "slicer"


def test_title_banner_has_text_runs():
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    banner = json.loads((REPORT_DIR / "pages" / pages["pageOrder"][0]
                         / "visuals" / "title-banner" / "visual.json")
                        .read_text(encoding="utf-8"))
    runs = banner["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"]
    text = "".join(r["value"] for r in runs)
    assert "SEC FY2025 Company Financials" in text
    assert "Profitability, Leverage & Cash Flow" in text


def test_table_sorted_by_revenue_descending():
    pages = json.loads((REPORT_DIR / "pages" / "pages.json").read_text(encoding="utf-8"))
    table = json.loads((REPORT_DIR / "pages" / pages["pageOrder"][0]
                        / "visuals" / "table-top-companies" / "visual.json")
                       .read_text(encoding="utf-8"))
    sort = table["visual"]["query"]["sortDefinition"]["sort"][0]
    assert sort["field"]["Column"]["Property"] == "Revenue"
    assert sort["direction"] == "Descending"


def test_validator_rejects_a_broken_binding(tmp_path):
    """The validator must actually fail when a field does not resolve."""
    from src import model_validator
    original = model_validator._read

    def broken_read(path):
        text = original(path)
        if path.name == "visual.json" and "table-top-companies" in str(path):
            return text.replace('"Property": "Revenue"',
                                '"Property": "NoSuchColumn"')
        return text

    model_validator._read = broken_read
    try:
        with pytest.raises(ValidationError):
            model_validator.validate_report()
    finally:
        model_validator._read = original


def test_full_validation_passes():
    summary = validate_model()
    assert summary["measures"] == 8
    assert validate_report()["visuals"] == 10
