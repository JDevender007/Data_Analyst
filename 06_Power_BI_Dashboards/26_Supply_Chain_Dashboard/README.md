<div align="center">

# 🚚 Supply Chain Dashboard (Power BI)

### A hand-authored Power BI project in developer mode (PBIP) on the DataCo order extract — TMDL semantic model (OrderLine grain + Date/Product/Region/ShippingMode dimensions, 8 DAX measures) and a one-page PBIR supply chain report with 10 visuals, all plain-text and validated without Power BI Desktop.

![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-37%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📌 Overview

Project 26 of the 50-project portfolio (fifth and final project of the Power BI category). Operations leadership needs one trustworthy view of **order fulfilment and profitability**: how much revenue the network moves, where profit actually comes from, and how reliable delivery is. The deliverable is a **Power BI project in developer mode** — `SupplyChain.pbip` opens in Power BI Desktop, but every artifact (semantic model in **TMDL**, report in **PBIR**) is plain text, so the whole model and report are version-controlled, diffable and testable in CI, with no `.pbix` binary anywhere.

Two headlines drive the design:
- **The late-delivery metric punishes speed.** First Class (1-day promise) runs late **95.3%** of the time; Standard Class (4-day promise) only **38.1%** — yet First Class ships in 2.0 days and Standard in 4.0. The average delay is **+1.0 day** vs **−0.0**. A team optimizing "on-time %" by slowing everything down would be optimizing the metric, not the outcome.
- **Profit is carried by a minority of lines.** **18.7%** of order lines lose money: −$3.88M of losses against $7.85M of gross profit leaves **$3.97M** net.

## 🎯 Business Problem

- "Are we delivering on time?" is unanswerable from the raw status column alone — late rate must be shown against each mode's promise, or faster modes look like the problem.
- Profit reporting at order level hides loss-making lines; the business needed per-line visibility.
- Regional teams wanted to know whether lateness is local (fix a warehouse) or systemic (fix the promise).
- The 84.5 MB / 53-column source extract is unusable as-is for a dashboard.
- The model needed to be verifiable (grain, keys, derived columns, measure logic) without opening Power BI Desktop.

## 🎯 Objectives

- Curate the source into a documented extract and load it through an M path parameter (`DataPath`).
- Build a dimensional semantic model: `OrderLine` grain fact + `Date`, `Product`, `Region`, `ShippingMode` dimensions, 4 relationships, 8 DAX measures.
- Generate the Date dimension for every day between first order and last shipment, and make `Month Name` sort chronologically via `sortByColumn`.
- Author a single-page supply chain report: 4 KPI cards, late-rate-by-mode chart, market bar, month column chart, market table and year slicer.
- Validate everything (TMDL structure, PBIR bindings, canvas layout, referential integrity, pinned totals) with 37 pytest checks and `pbir validate --all`.

## ❓ Business Questions

1. How many orders and order lines is the network moving, and what is the total revenue and profit?
2. Which shipping mode is least reliable, and is that a speed problem or a promise problem?
3. Is lateness concentrated in one market or flat across all of them?
4. How much of the profit comes from how few lines?
5. Which departments and products carry the profit?
6. Is there meaningful seasonality in sales?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/dataCo_supply_chain_curated.csv` (180,519 × 19) |
| Source | DataCo Smart Supply Chain extract, via Hugging Face (`alalfi/SupplyChainDataset`) |
| Original file | `DataCoSupplyChainDataset.csv` — 180,519 × 53, 84.5 MB |
| Grain | One row per order line (`Order Line Id` unique) |
| Orders | **65,752** (2.75 lines per order) |
| Period | Orders 2015-01-01 → 2018-01-31 · shipments to 2018-02-06 |
| Products | 118 in 11 departments / 50 categories |
| Geography | 23 order regions in 5 markets |
| Shipping modes | 4 (Same Day 0d · First Class 1d · Second Class 2d · Standard Class 4d) |
| Missing values | 0 in the 19 curated columns |

Data-quality handling (documented, not hidden):
- **Deliberate curation**: 19 of the 53 source columns are kept (order, dates, geography, product, shipping, money). Customer PII, payment credentials, product image URLs, lat/long and the 86%-null `Order_Zipcode` are dropped; the full mapping is in `Dataset/raw/data_dictionary.md`, and the original file is one public download away.
- **Dates normalised** from M/D/Y to ISO 8601 so no consumer can misparse day vs month.
- **Two near-duplicate profit columns**: `Benefit_per_order` and `Order_Profit_Per_Order` differ by ~$0.01 in total; the model keeps `Order_Profit_Per_Order` as `Profit` and documents the choice.
- **Empty product descriptions**: `Product_Description` is null for all 180,519 rows in the source and was dropped.
- **Consistency verified**: `Late Delivery Risk = 1` exactly matches `Delivery Status = Late delivery` (pinned by a test).

## 🛠️ Technologies

Power BI Developer Mode (PBIP) · TMDL · PBIR · `pbir` CLI · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
26_Supply_Chain_Dashboard/
├── Dataset/raw/
│   ├── dataCo_supply_chain_curated.csv  # 180,519 x 19 (curated from the 53-col original)
│   ├── data_dictionary.md              # curated columns + what was dropped
│   └── SOURCE_README.md                # provenance + regeneration snippet
├── SupplyChain.pbip                    # Power BI project entry point
├── SupplyChain.SemanticModel/          # TMDL model (plain text)
│   └── definition/
│       ├── model.tmdl                  # refs, culture, data-access options
│       ├── database.tmdl               # compatibilityLevel 1550
│       ├── relationships.tmdl          # 4 relationships (GUID-named)
│       ├── expressions.tmdl            # DataPath M parameter
│       └── tables/                     # OrderLine (15 cols + 8 measures), Date (7),
│                                       # Product (4), Region (2), ShippingMode (2)
├── SupplyChain.Report/                 # PBIR report (plain text)
│   └── definition/pages/a3e7c1f9…/      # "Supply Chain Dashboard": 10 visuals
├── src/
│   ├── data_loader.py                  # CSV load + keys + star schema
│   ├── analysis.py                    # KPIs, shipping/market/department cuts
│   ├── model_validator.py             # TMDL + PBIR parser and structural validator
│   └── visualization.py               # 8 charts incl. dashboard layout preview
├── notebooks/supply_chain_analysis.ipynb  # (executed, 0 errors)
├── outputs/charts/                    # late_by_shipping, sales_by_market,
│                                       # monthly_trend, profit_by_department,
│                                       # delivery_status_mix, profit_distribution,
│                                       # late_by_market, dashboard_layout
├── outputs/processed_data/            # kpis.json, shipping_summary, market_summary,
│                                       # department_summary, monthly_trend
├── outputs/reports/analysis_summary.md
├── tests/test_project.py              # 37 tests (data + TMDL + PBIR layers)
├── run_analysis.py
└── requirements.txt
```

---

## ⚙️ Methodology

1. **Acquire & curate** — download the DataCo extract, keep the 19 analytical columns of all 180,519 rows, normalise dates, document the mapping.
2. **Profile** — grain uniqueness, key cardinality, late-risk vs status consistency, profit sign distribution, date range.
3. **Model (TMDL)** — `OrderLine` grain (15 columns = 6 keys/ids + 8 measures of record + `Order Date Key`), `Date` generated for all 1,133 days, `Product`/`Region` grouped from the CSV, `ShippingMode` static with promised days; 4 one-to-many relationships.
4. **Report (PBIR)** — one page, 1280×720: title banner, 4 KPI cards, late-rate-by-mode column chart (worst first), market bar, month column chart, market table (sorted by sales), year slicer.
5. **Validate** — `pbir validate --all` (schema + field resolution + QA) and a Python validator that parses the TMDL/PBIR text directly: refs vs table files, measures vs DAX references, relationship endpoints, unbound fields, canvas bounds, visual overlaps.
6. **Cross-check** — pandas reproduces every measure from the raw rows; 37 tests pin the published totals and referential integrity.

---

## 📈 Key Results (verified run output)

### Headline KPIs (pandas = DAX measures)
| KPI | Value |
|---|---:|
| Order Lines | 180,519 |
| Orders | 65,752 |
| Total Sales | $36.78M |
| Total Profit | $3.97M |
| Profit Margin | 10.78% |
| Late Delivery Rate | 54.83% |
| Avg Shipping Days | 3.50 |
| Avg Delay vs Promise | +0.57 days |

### Delivery reliability by shipping mode
| Mode | Promise | Lines | Late rate | Avg actual days | Avg delay |
|---|---:|---:|---:|---:|---:|
| First Class | 1 day | 27,814 | **95.3%** | 2.0 | +1.00 |
| Second Class | 2 days | 35,216 | 76.6% | 4.0 | +1.99 |
| Same Day | 0 days | 9,737 | 45.7% | 0.48 | +0.48 |
| Standard Class | 4 days | 107,752 | **38.1%** | 4.0 | −0.00 |

### Market performance
| Market | Lines | Sales | Profit | Margin | Late rate |
|---|---:|---:|---:|---:|---:|
| Europe | 50,252 | $10.87M | $1.17M | 10.76% | 55.2% |
| LATAM | 51,594 | $10.28M | $1.12M | 10.93% | 54.4% |
| Pacific Asia | 41,260 | $8.27M | $0.86M | 10.37% | 55.0% |
| USCA | 25,799 | $5.07M | $0.56M | 11.14% | 54.8% |
| Africa | 11,614 | $2.29M | $0.25M | 10.99% | 54.6% |

### Profit by department
| Department | Lines | Sales | Profit | Margin |
|---|---:|---:|---:|---:|
| Fan Shop | 66,861 | $17.11M | **$1.83M** | 10.72% |
| Apparel | 48,998 | $7.98M | $0.88M | 11.06% |
| Golf | 33,220 | $4.61M | $0.50M | 10.79% |
| Footwear | 14,525 | $4.01M | $0.41M | 10.24% |
| Outdoors | 9,686 | $1.25M | $0.15M | 11.59% |
| Technology | 1,465 | $1.04M | $0.11M | 10.89% |
| Fitness | 2,479 | $0.40M | $0.05M | 11.72% |
| Discs Shop | 2,026 | $0.23M | $0.02M | 10.57% |
| Health and Beauty | 362 | $0.11M | $0.01M | 8.95% |
| Pet Shop | 492 | $0.04M | $0.004M | 8.64% |
| Book Shop | 405 | $0.01M | **$0.001M** | 7.02% |

## 🔍 Key Findings

1. **Faster shipping is late more often** (First Class 95.3% vs Standard 38.1%) because the promise shrinks faster than the operation: actual days are 2.0 vs 4.0, delays +1.0 vs −0.0. Any "on-time %" target must be read per mode.
2. **Lateness is systemic**: market late rates span only **0.85 pp** (54.4%–55.2%) while market sales span $2.3M–$10.9M. A regional fix would not move the metric.
3. **Profit is concentrated and partly destroyed**: 18.7% of lines lose $3.88M, cutting $7.85M gross to $3.97M net. Margin is remarkably uniform (~10.8%) across departments and markets.
4. **Fan Shop carries the network**: $17.1M sales and $1.83M profit (46% of profit) on 37% of lines; the smallest department (Book Shop) still runs a 7.0% margin.
5. **Seasonality is mild**: monthly sales hover around ~$1M across 37 months (the weakest month is the partial January 2018 with one month of data).
6. **Delivery status is dominated by late delivery**: 98,977 of 180,519 lines (54.8%), vs 41,592 advance, 32,196 on time and 7,754 canceled.

## 💼 Business Recommendations

1. Report on-time performance **per promise**, not as one number; the first-class promise (1 day) is currently unrealistic at a 2-day median operation.
2. Attack **profit leakage** first: 33,784 loss lines worth −$3.88M deserve a discount and returns review before any revenue initiative.
3. Treat lateness as a **network-wide operations problem** (flat across markets) rather than a regional one.
4. Use the year slicer to review the full years (2015–2017) and never read 2018 (January only) as a decline.
5. Keep the anonymised venue codes honest in any extension: the source documents no mapping from code to real channel.

## 🚀 Installation

```powershell
cd D:\Projects\Data_Analyst\06_Power_BI_Dashboards\26_Supply_Chain_Dashboard
python -m pip install --user -r requirements.txt
```

Optional (report authoring/validation CLI used to build the PBIR files):

```powershell
python -m pip install --user powerbi-report-builder   # provides `pbir`
```

## ▶️ Usage

```powershell
# Full pipeline: star schema -> measures -> charts + summary
python run_analysis.py

# Test suite (37 checks: dataset pins, referential integrity, TMDL structure, PBIR layout)
python -m pytest tests -q

# Structural validator for the PBIP artifacts (same checks the tests use)
python -m src.model_validator

# Notebook (already executed in-repo)
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/supply_chain_analysis.ipynb"

# Report gate (0 errors / 0 warnings expected)
pbir validate "SupplyChain.Report" --all
```

## ✅ Validation

| Gate | Result |
|---|---|
| `pbir validate "SupplyChain.Report" --all` | ✓ passed — 1 page, 10 visuals, 23 fields, 0 errors, 0 warnings |
| `python -m src.model_validator` | ✓ passed — 5 tables, 8 measures, 4 relationships, 10 visuals, 23 bindings |
| `python -m pytest tests -q` | ✓ **37 passed** |
| `python run_analysis.py` | ✓ complete — 8 charts, 5 processed files, 1 summary |
| Notebook execution | ✓ 25 cells, 13 code cells, 0 errors, 3 figures |

Pinned totals (any drift fails the suite): 180,519 order lines · 65,752 orders · $36,784,735.12623 sales · $3,966,902.97 profit · margin 0.1078410094944881 · late rate 0.5482913155955883 · avg shipping days 3.4976539865609713 · avg delay 0.5658074773292561 · 33,784 loss lines (−$3,883,547.35) · Date dim 1,133 days · 118 products · 23 regions · 4 shipping modes.

## 📚 What I Learned

- **A rate without its denominator lies.** Late % is highest for the fastest mode; pairing each rate with the promise and the actual days turned a misleading metric into the dashboard's central insight.
- **Referential-integrity tests catch loader bugs that aggregate tests miss** — every fact key must resolve in its dimension (all four relationships are tested).
- **Curate big extracts deliberately.** 84.5 MB × 53 columns became 30.8 MB × 19 with a documented mapping; nothing analytical was lost and git stays usable.
- **`sortByColumn` is reusable for any ordinal attribute** (here `Month Name` by `Month`), not just months from a date table.
- **The validator must parse what the generator writes**: an unquoted `sortByColumn: Month` broke a quote-only regex; TMDL permits both forms, so the parser must too.
- **Partial periods must be flagged, not averaged in**: January 2018 is one month of data and is the "weakest" month by construction.

## 📖 References

- [DataCo Smart Supply Chain for Big Data Analysis (Kaggle)](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
- [Hugging Face mirror used for download](https://huggingface.co/datasets/alalfi/SupplyChainDataset)
- [Power BI developer mode (PBIP/TMDL/PBIR)](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [Sort by column in Power BI / TMDL sortByColumn](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-sort-by-column)

---

*Project 26 of 50 · Data Analyst Portfolio · Category 06: Power BI Dashboards (5/5)*
