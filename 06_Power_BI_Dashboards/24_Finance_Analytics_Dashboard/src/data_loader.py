"""Data loading for the Finance Analytics Dashboard project.

Loads the SEC XBRL FY2025 long-format fundamentals extract and the SEC
company master, applies exactly the same transformations as the Power BI
semantic model's M queries (unit filter, metric filter, pivot, SIC sector
roll-up, debt coalescing, derived ratios), and returns analysis-ready frames.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LONG_PATH = ROOT / "Dataset" / "raw" / "fundamentals_FY2025_long.csv"
COMPANIES_PATH = ROOT / "Dataset" / "raw" / "companies.csv"

# Reported units the model keeps. Everything else (foreign currency, pure
# text facts, per-share values in non-USD) is filtered out before the pivot.
ALLOWED_UNITS = {"USD", "USD/shares", "shares"}

# The 14 metric columns the model pivots into Financials. `weighted_avg_shares_basic`
# exists in the source but is excluded so the fact table stays at 13 measures
# plus the two derived ratios.
METRICS = [
    "capex",
    "cash_and_equivalents",
    "eps_basic",
    "eps_diluted",
    "long_term_debt_noncurrent",
    "long_term_debt_total",
    "net_income",
    "operating_cash_flow",
    "revenue",
    "shares_outstanding",
    "stockholders_equity",
    "total_assets",
    "total_liabilities",
    "weighted_avg_shares_diluted",
]

METRIC_RENAMES = {
    "capex": "Capex",
    "cash_and_equivalents": "Cash and Equivalents",
    "eps_basic": "EPS Basic",
    "eps_diluted": "EPS Diluted",
    "long_term_debt_noncurrent": "Long Term Debt Noncurrent",
    "long_term_debt_total": "Long Term Debt Total",
    "net_income": "Net Income",
    "operating_cash_flow": "Operating Cash Flow",
    "revenue": "Revenue",
    "shares_outstanding": "Shares Outstanding",
    "stockholders_equity": "Stockholders Equity",
    "total_assets": "Total Assets",
    "total_liabilities": "Total Liabilities",
    "weighted_avg_shares_diluted": "Weighted Avg Shares Diluted",
}

# SIC major-group -> reporting sector. This is the single classification rule
# shared with the M query in FinanceAnalytics.SemanticModel; keep the two in
# sync. Order matters: the first matching branch wins.
SECTOR_RULES: list[tuple[str, str, list[tuple[int, int]]]] = [
    ("AGR", "Agriculture, Forestry & Fishing", [(1, 9)]),
    ("ENR", "Mining & Energy", [(10, 14)]),
    ("CON", "Construction", [(15, 17)]),
    ("CGR", "Consumer & Retail", [(20, 23), (52, 59), (75, 79)]),
    ("WHS", "Wholesale Trade", [(50, 51)]),
    ("FIN", "Finance & Insurance", [(60, 67)]),
    ("BIZ", "Business Services", [(70, 73)]),
    ("HLT", "Healthcare & Social Assistance", [(80, 89)]),
    ("CHE", "Chemicals & Pharmaceuticals", [(28, 29)]),
    ("MET", "Manufacturing & Materials", [(24, 27), (30, 35)]),
    ("TEC", "Technology & Electronics", [(36, 39)]),
    ("UTL", "Transportation & Utilities", [(40, 49)]),
    ("UNC", "Unclassified", []),
]

SECTOR_NAMES = {code: name for code, name, _ in SECTOR_RULES}


def sector_code(sic) -> str:
    """Map an SEC SIC code to its reporting sector (mirrors the M expression).

    Null or unparsable SIC codes fall through to ``UNC``.
    """
    if sic is None or (isinstance(sic, float) and np.isnan(sic)):
        return "UNC"
    try:
        group = int(sic) // 100
    except (TypeError, ValueError):
        return "UNC"
    for code, _name, ranges in SECTOR_RULES:
        if any(lo <= group <= hi for lo, hi in ranges):
            return code
    return "UNC"


def load_companies(path: Path | str = COMPANIES_PATH) -> pd.DataFrame:
    """Load the SEC company master and attach the SIC-derived sector code."""
    df = pd.read_csv(path, encoding="utf-8", encoding_errors="replace",
                     low_memory=False)
    df["Sector Code"] = df["sic"].map(sector_code)
    return df


def load_financials(long_path: Path | str = LONG_PATH,
                    companies_path: Path | str = COMPANIES_PATH) -> pd.DataFrame:
    """Rebuild the Financials fact table exactly as the semantic model does.

    Steps mirror the M query: keep USD-reported facts, keep the 14 model
    metrics, pivot long -> wide, coalesce the long-term-debt fallback, join
    the fiscal period and the sector code, then derive the two ratio columns.

    Returns
    -------
    pandas.DataFrame
        One row per CIK (6,016 rows) with 19 columns: the key/segment columns,
        13 raw metrics and the two derived ratios.
    """
    long = pd.read_csv(long_path, encoding="utf-8", encoding_errors="replace",
                       low_memory=False)

    # Unit filter -> metric filter (same as the model).
    long = long[long["unit"].isin(ALLOWED_UNITS)]
    long = long[long["metric"].isin(METRICS)]

    # Fiscal period grain: one (cik, fiscal_year, period_end) per company.
    periods = (long[["cik", "fiscal_year", "period_end"]]
               .drop_duplicates(subset=["cik"]))

    # Long -> wide pivot. The pre-flight check proves every metric is present
    # after the unit filter, so no fill value is needed.
    wide = long.pivot_table(index="cik", columns="metric", values="value",
                            aggfunc="first")
    wide = wide.rename(columns=METRIC_RENAMES).reset_index()

    # Debt fallback: total when tagged, otherwise the noncurrent component.
    wide["Long Term Debt Total"] = (
        wide["Long Term Debt Total"].fillna(wide["Long Term Debt Noncurrent"])
    )
    wide = wide.drop(columns=["Long Term Debt Noncurrent"])

    # Join the fiscal period back on (cik is unique after drop_duplicates).
    df = wide.merge(periods, on="cik", how="left")
    df = df.rename(columns={"fiscal_year": "Fiscal Year",
                            "period_end": "Period End"})
    df["Period End"] = pd.to_datetime(df["Period End"], errors="coerce")

    # Join the SIC-derived sector code from the company master.
    companies = load_companies(companies_path)
    df = df.merge(companies[["cik", "Sector Code"]], on="cik", how="left")

    # Derived ratios (blank-safe, mirroring DAX DIVIDE).
    revenue = df["Revenue"]
    equity = df["Stockholders Equity"]
    df["Net Margin"] = np.where(
        revenue.isna() | (revenue == 0) | df["Net Income"].isna(),
        np.nan, df["Net Income"] / revenue)
    df["Return on Equity"] = np.where(
        df["Net Income"].isna() | equity.isna() | (equity == 0),
        np.nan, df["Net Income"] / equity)

    df = df.rename(columns={"cik": "Company Key"})
    ordered = ["Company Key", "Sector Code", "Fiscal Year", "Period End",
               "Revenue", "Net Income", "Operating Cash Flow", "Capex",
               "Total Assets", "Total Liabilities", "Stockholders Equity",
               "Cash and Equivalents", "Long Term Debt Total", "EPS Basic",
               "EPS Diluted", "Shares Outstanding",
               "Weighted Avg Shares Diluted", "Net Margin", "Return on Equity"]
    return df[[c for c in ordered if c in df.columns]].reset_index(drop=True)


def build_model(long_path: Path | str = LONG_PATH,
                companies_path: Path | str = COMPANIES_PATH) -> dict[str, pd.DataFrame]:
    """Return the three frames of the star schema: fact + two dimensions."""
    financials = load_financials(long_path, companies_path)
    companies = load_companies(companies_path)

    company_dim = companies[[
        "cik", "entity_name", "ticker", "exchange", "sic",
        "sic_description", "filer_category", "state_of_incorporation",
        "Sector Code",
    ]].rename(columns={
        "cik": "Company Key",
        "entity_name": "Company Name",
        "ticker": "Ticker",
        "exchange": "Exchange",
        "sic": "SIC",
        "sic_description": "SIC Description",
        "filer_category": "Filer Category",
        "state_of_incorporation": "State of Incorporation",
    }).sort_values("Company Key").reset_index(drop=True)

    sector_dim = pd.DataFrame(
        [{"Sector Code": code, "Sector Name": name,
          "SIC Range": _ranges(code)}
         for code, name, _ in SECTOR_RULES]
    )
    return {"Financials": financials, "Company": company_dim,
            "Sector": sector_dim}


def _ranges(code: str) -> str:
    for c, _n, ranges in SECTOR_RULES:
        if c == code:
            if not ranges:
                return "n/a"
            return ", ".join(f"{lo:02d}-{hi:02d}" for lo, hi in ranges)
    return "n/a"


def summarise_dimensions(financials: pd.DataFrame,
                         companies: pd.DataFrame) -> dict[str, int]:
    """Cardinality snapshot of the model's dimensions and fact grain."""
    return {
        "fact_rows": int(len(financials)),
        "companies": int(companies["Company Key"].nunique()),
        "sectors": int(financials["Sector Code"].nunique()),
        "fiscal_years": int(financials["Fiscal Year"].nunique()),
        "companies_with_revenue": int(financials["Revenue"].notna().sum()),
    }
