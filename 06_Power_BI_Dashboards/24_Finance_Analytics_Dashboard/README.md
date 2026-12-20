<div align="center">

# 💼 Finance Analytics Dashboard (Power BI)

### A hand-authored Power BI project in developer mode (PBIP) on SEC XBRL FY2025 company financials — TMDL semantic model (Financials grain + Company/Sector dimensions, 8 DAX measures) and a one-page PBIR report with 10 visuals, all plain-text and validated without Power BI Desktop.

![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-33%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📌 Overview

Project 24 of the 50-project portfolio (third project of the Power BI category). Finance leadership needs one trustworthy view of **U.S. public-company financial health** for FY2025: how much revenue the market's filers generate, how profitable they actually are, how levered they sit, and how much cash they really produce — with the ability to slice by sector. The deliverable is not a chart — it is a **Power BI project in developer mode**: `FinanceAnalytics.pbip` opens in Power BI Desktop, but every artifact (semantic model in **TMDL**, report in **PBIR**) is plain text, so the whole model and report are version-controlled, diffable and testable in CI — no `.pbix` binary anywhere.

The analytical headline of this project: **scale changes the answer.** Aggregate net margin across all filers is **9.09%**, but the *median company* earns **0.89%** — a 10× gap driven by revenue concentration in a handful of mega-caps. The dashboard shows both, by design.

## 🎯 Business Problem

- "How profitable are U.S. public companies?" has no single answer — the aggregate and the median disagree by an order of magnitude, and spreadsheets quietly pick one.
- Sector comparisons were impossible: SIC codes don't roll up into sectors anyone uses, and multi-currency XBRL facts silently poison totals.
- The long-format XBRL extract (one row per metric) cannot be pivoted safely without proving no duplicate `(cik, metric)` pairs exist.
- Model correctness (pivot grain, unit filtering, debt fallback, blank-safe ratios) had to be verifiable without opening Power BI Desktop.

## 🎯 Objectives

- Load **both** raw CSVs through M path parameters (`DataPath`, `CompaniesPath`) so the model is portable and refreshable.
- Build a dimensional semantic model: `Financials` grain table + `Company` and `Sector` dimensions, 2 relationships, 8 DAX measures.
- Pivot the 14 long-format metrics into wide columns in M, coalesce the long-term-debt fallback, and derive blank-safe ratio columns.
- Author a single-page finance report: 4 KPI cards, sector margin and ROE charts, top-company revenue table, revenue donut, sector slicer.
- Validate everything (TMDL structure, PBIR bindings, canvas layout, data totals) with 33 pytest checks and `pbir validate --all`.

## ❓ Business Questions

1. What is the total FY2025 revenue and net income of U.S. filers — and what does the *typical* company earn?
2. Which sectors are most profitable on a median-company basis vs a revenue-weighted basis?
3. Who are the largest filers, and how concentrated is revenue at the top?
4. How levered is the median filer (debt/assets), and where does leverage actually cluster?
5. After capex, how much free cash flow does the market actually produce?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/fundamentals_FY2025_long.csv` (71,750 × 32) + `companies.csv` (6,019 × 11) |
| Source | Hugging Face `rowshelf/us-company-financials` — SEC XBRL company facts (FY2025) |
| Grain | Long format: one row per `(cik, metric, unit, period)` → pivoted to one row per company |
| Fact rows | **6,016 companies** after USD unit filter (of 6,019 registrants) |
| Revenue | **$25.42T** total reported · 4,682 companies with revenue |
| Net income | **$2.31T** total → aggregate net margin **9.09%** |
| Sectors | 13 SIC major-group roll-ups (FIN 1,480 · CHE 834 · BIZ 797 · TEC 748 · … · AGR 30) |

Data-quality handling (documented, not hidden):
- **Multi-currency filter**: the source contains facts in many currencies; the M query (and the Python twin) keep only `USD`, `USD/shares` and `shares` units before any aggregation. Foreign-currency facts never touch a total.
- **Pivot safety proven**: 0 duplicate `(cik, metric)` pairs in the filtered source → `Table.Pivot` never needs an aggregation function (pinned by a test).
- **Debt fallback**: `Long Term Debt Total` falls back to `Long Term Debt Noncurrent` when the total tag is absent (`Table.ReplaceValue`), then the noncurrent column is dropped.
- **Blank-safe ratios**: `Net Margin` and `Return on Equity` columns are null exactly where the denominator is 0 or missing — mirroring DAX `DIVIDE`.
- **SIC → sector**: one shared rule (implemented identically in M and `src/data_loader.py`) maps major groups to 12 named sectors + `Unclassified`; 171 null-SIC filers (mostly BDCs) land in UNC.

## 🛠️ Technologies

Power BI Developer Mode (PBIP) · TMDL · PBIR · `pbir` CLI · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
24_Finance_Analytics_Dashboard/
├── Dataset/raw/
│   ├── fundamentals_FY2025_long.csv   # 71,750 long-format XBRL facts
│   └── companies.csv                  # 6,019 SEC registrants (company master)
├── FinanceAnalytics.pbip              # Power BI project entry point
├── FinanceAnalytics.SemanticModel/    # TMDL model (plain text)
│   └── definition/
│       ├── model.tmdl                 # refs, culture, data-access options
│       ├── database.tmdl              # compatibilityLevel 1550
│       ├── relationships.tmdl         # 2 relationships (GUID-named)
│       ├── expressions.tmdl           # DataPath + CompaniesPath parameters
│       └── tables/                    # Financials (19 cols + 8 measures), Company (9), Sector (3)
├── FinanceAnalytics.Report/           # PBIR report (plain text)
│   └── definition/pages/8c4d1f7a…/    # "Finance Dashboard": 10 visuals
├── src/
│   ├── data_loader.py                 # unit filter + pivot + sector rule + ratios
│   ├── analysis.py                    # KPIs, sector summary, top companies, liquidity
│   ├── model_validator.py             # TMDL + PBIR parser and structural validator
│   └── visualization.py               # 7 charts incl. dashboard layout preview
├── notebooks/finance_analysis.ipynb   # (executed, 0 errors)
├── outputs/charts/                    # sector_net_margin, sector_return_on_equity,
│                                      # sector_scale_vs_margin, revenue_concentration,
│                                      # aggregate_vs_median, top_companies_revenue,
│                                      # dashboard_layout
├── outputs/processed_data/            # kpis.json, sector_summary, top_companies,
│                                      # liquidity_profile, largest_losses
├── outputs/reports/analysis_summary.md
├── tests/test_project.py              # 33 tests (data + TMDL + PBIR layers)
├── run_analysis.py
└── requirements.txt
```

---

## ⚙️ Methodology

1. **Acquire** — download the SEC XBRL FY2025 long extract + company master into `Dataset/raw/` so the repo is self-contained (real public data, no synthetic rows).
2. **Prove the pivot** — pre-flight checks confirm all 14 metrics survive the unit filter and no `(cik, metric)` pair repeats, so `Table.Pivot` is deterministic.
3. **Model (TMDL)** — `Financials` grain (19 columns = 4 keys/segments + 13 metrics + 2 derived ratios, 8 measures) built by an M query that filters units → metrics, pivots, coalesces debt, joins period + sector, and derives ratios; `Company` (9 columns) and `Sector` (3 columns, in-model `Table.FromRows`) dimensions; 2 one-to-many relationships.
4. **Report (PBIR)** — one page, 1280×720: title banner, 4 KPI cards, median-margin column chart, median-ROE bar chart, top-15 revenue table (sorted desc), revenue donut, sector slicer. Every field binding written as `role:Table.Field` and checked against the model.
5. **Validate** — `pbir validate --all` (schema + field resolution + QA) and a Python validator that parses the TMDL/PBIR text directly: refs vs table files, measures vs DAX references, relationship endpoints, unbound fields, canvas bounds, visual overlaps.
6. **Cross-check** — pandas reproduces every measure from the raw rows; 33 tests pin the published totals.

---

## 📈 Key Results (verified run output)

### Headline KPIs (pandas = DAX measures)
| KPI | Value |
|---|---:|
| Company Count | 6,016 |
| Total Revenue | $25.42T |
| Total Net Income | $2.31T |
| Aggregate Net Margin | 9.09% |
| Median Net Margin | 0.89% |
| Median Return on Equity | 5.09% |
| Median Debt to Assets | 25.21% |
| Free Cash Flow | $1.93T |

### Sector snapshot (by total revenue)
| Sector | Companies | Revenue | Median margin | Median ROE |
|---|---:|---:|---:|---:|
| Consumer & Retail | 490 | $5.19T | 1.0% | 9.1% |
| Finance & Insurance | 1,480 | $5.02T | 10.0% | 7.0% |
| Technology & Electronics | 748 | $2.72T | −4.5% | −0.0% |
| Business Services | 797 | $2.64T | −2.6% | 4.7% |
| Transportation & Utilities | 393 | $2.57T | 5.2% | 8.0% |
| Chemicals & Pharmaceuticals | 834 | $2.33T | **−39.0%** | −30.4% |
| Manufacturing & Materials | 386 | $2.04T | 3.7% | 7.9% |
| Wholesale Trade | 124 | $1.71T | 1.0% | 7.7% |
| Healthcare & Social Assistance | 251 | $0.43T | −2.2% | 7.3% |
| Mining & Energy | 233 | $0.42T | 1.6% | 2.8% |
| Construction | 79 | $0.31T | 3.6% | 13.5% |
| Agriculture, Forestry & Fishing | 30 | $0.04B | −10.0% | 4.5% |
| Unclassified | 171 | $0.7B | 8.6% | 7.0% |

### Top 5 filers by revenue
| Company | Revenue | Net margin |
|---|---:|---:|
| Amazon.com, Inc. | $716.9B | 10.8% |
| Walmart Inc. | $681.0B | 2.9% |
| UnitedHealth Group | $447.6B | 2.7% |
| Apple Inc. | $416.2B | 26.9% |
| Alphabet Inc. | $402.8B | 32.8% |

## 🔍 Key Findings

1. **Aggregate ≠ median — by 10×.** The revenue-weighted margin is 9.09%; the median company earns 0.89%. The top 15 filers alone are ~28% of all reported revenue, so any "how profitable is Corporate America?" answer must state which statistic it means.
2. **Sector dispersion dominates the story.** Median margins run from CHE at **−39.0%** (a long tail of pre-revenue biotechs — 70%+ of CHE filers have negative margins) to FIN at **+10.0%**. The negative tail is R&D intensity, not operational failure at scale.
3. **The scale-vs-profitability scatter separates the market.** Big-revenue sectors (CGR, FIN) sit near or above zero margin; small-revenue, high-R&D sectors (CHE, AGR) sit deep negative — bubble size (company count) shows FIN is also the *most populated* sector.
4. **Leverage is moderate at the median (25.2% debt/assets)** but heavily right-skewed: finance and utility filers sit far above it while most operating companies carry little long-term debt.
5. **Cash conversion is real.** Free cash flow of **$1.93T** = $3.38T operating cash flow − $1.46T capex: the aggregate filer converts a meaningful share of earnings into cash even after heavy investment.

## 💼 Business Recommendations

1. Open `FinanceAnalytics.pbip` in Power BI Desktop for the live dashboard; use the sector slicer in review meetings.
2. Never quote a single "average margin" — publish aggregate **and** median side by side (the dashboard's KPI row does exactly this).
3. Treat the CHE −39% median as an R&D-intensity signal, not a distress signal; filter to revenue-generating filers before drawing conclusions.
4. Extend the model with a prior-year partition (FY2024) to make the measures time-aware before adding trend pages.
5. Add a filer-size band (large accelerated / accelerated / smaller) to slice scale effects without leaving the sector lens.

## 🚀 Installation

```powershell
cd D:\Projects\Data_Analyst\06_Power_BI_Dashboards\24_Finance_Analytics_Dashboard
python -m pip install --user -r requirements.txt
```

Optional (report authoring/validation CLI used to build the PBIR files):

```powershell
python -m pip install --user powerbi-report-builder   # provides `pbir`
```

## ▶️ Usage

```powershell
# Full pipeline: star schema → measures → validation → charts + summary
python run_analysis.py

# Test suite (33 checks: dataset pins, TMDL structure, PBIR layout)
python -m pytest tests -q

# Structural validator for the PBIP artifacts (same checks the tests use)
python -m src.model_validator

# Notebook (already executed in-repo)
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/finance_analysis.ipynb"

# Report gate (0 errors / 0 warnings expected)
pbir validate "FinanceAnalytics.Report" --all
```

## ✅ Validation

| Gate | Result |
|---|---|
| `pbir validate "FinanceAnalytics.Report" --all` | ✓ passed — 1 page, 10 visuals, 23 fields, 0 errors, 0 warnings |
| `python -m src.model_validator` | ✓ passed — 3 tables, 8 measures, 2 relationships, 10 visuals, 23 bindings |
| `python -m pytest tests -q` | ✓ **33 passed** |
| `python run_analysis.py` | ✓ complete — 7 charts, 5 processed files, 1 summary |
| Notebook execution | ✓ 24 cells, 13 code cells, 0 errors |

Pinned totals (any drift fails the suite): 6,016 fact rows · 6,019 companies · $25,415,208,046,221 revenue · $2,310,491,089,988 net income · aggregate margin 0.0909097846 · median margin 0.0088664274 (n=4,258) · median ROE 0.0509187196 (n=5,137) · median debt/assets 0.2520682582 (n=2,938) · FCF $1,926,161,990,570.

## 📚 What I Learned

- **Hand-authored PBIP scales to multi-parameter models**: two path parameters (`DataPath` + `CompaniesPath`) work exactly like one — expressions.tmdl just declares both, and each M partition reads the one it needs.
- **Prove pivot safety before shipping M**: the `Table.Pivot` call is only deterministic if no `(cik, metric)` pair repeats; a 3-line pandas pre-flight check plus a pinned test turns a silent-blur risk into a guaranteed invariant.
- **`pbir` catches field-kind mismatches**: sorting a table by a `Measure`-serialized field that the model defines as a `Column` fails validation (`FIELD_KIND_MISMATCH`) — the sortDefinition must mirror the model's field kind exactly.
- **Aggregate and median are different questions.** Designing the KPI row to show both (rather than picking one) turned a potential reporting dispute into the dashboard's core insight.
- **A shared classification rule (M + Python) is a maintenance contract**: the SIC→sector nested-if exists twice; a test that pins the mapping at boundary codes (1799→CON, 6022→FIN, 1040→ENR) keeps the two implementations honest.

## 📖 References

- [SEC XBRL company facts (EDGAR)](https://www.sec.gov/edgar/sec-api-documentation)
- [rowshelf/us-company-financials (Hugging Face)](https://huggingface.co/datasets/rowshelf/us-company-financials)
- [SIC code major groups (SEC)](https://www.sec.gov/corpfin/division-of-corporation-finance-standard-industrial-classification-sic-code-list)
- [Power BI developer mode (PBIP/TMDL/PBIR)](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)

---

*Project 24 of 50 · Data Analyst Portfolio · Category 06: Power BI Dashboards (3/5)*
