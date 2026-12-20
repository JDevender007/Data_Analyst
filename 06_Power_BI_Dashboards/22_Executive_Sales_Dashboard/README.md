<div align="center">

# 📊 Executive Sales Dashboard (Power BI)

### A hand-authored Power BI project in developer mode (PBIP) on Sample Superstore — TMDL star-schema semantic model (Orders fact + Date/Customer/Product dimensions, 9 DAX measures) and a one-page PBIR executive report with 10 visuals, all plain-text and validated without Power BI Desktop.

![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-17%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 22 of the 50-project portfolio (first project of the Power BI category). Leadership needs one executive view of the Sample Superstore business: are we growing, is the growth profitable, where does profit leak, and which products/regions deserve attention. The deliverable is not a chart — it is a **Power BI project in developer mode**: `ExecutiveSales.pbip` opens in Power BI Desktop, but every artifact (semantic model in **TMDL**, report in **PBIR**) is plain text, so the whole model and report are version-controlled, diffable and testable in CI — no `.pbix` binary anywhere.

## 🎯 Business Problem

- Executive reporting lived in ad-hoc spreadsheets with no shared definitions of "sales", "profit" or "order".
- Analysts could not answer "how did margin move?" without rebuilding pivot tables each time.
- The report needed to be reproducible: anyone should be able to clone the repo, open the `.pbip`, and get the same dashboard.
- Model correctness had to be verifiable without opening Power BI Desktop.

## 🎯 Objectives

- Mirror the Sample Superstore workbook to CSV and load it through an M parameter (`DataPath`) so the model is portable.
- Build a star-schema semantic model: 1 fact table, 3 dimensions, 3 relationships, 9 DAX measures.
- Author a single-page executive report: 4 KPI cards, monthly trend, sub-category bar, regional table, segment donut, category slicer.
- Validate everything (TMDL structure, PBIR bindings, canvas layout, data totals) with 17 pytest checks and `pbir validate --all`.

## ❓ Business Questions

1. How have sales and profit trended monthly and annually since 2014?
2. Which regions and sub-categories drive revenue — and which destroy profit?
3. What is the overall margin, and is the mix improving or eroding?
4. Can an executive slice the story by category themselves?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/superstore_orders.csv` (mirror of `Sample_Superstore.xlsx`, sheet `Orders`) |
| Source | Tableau Sample Superstore (public teaching dataset) |
| Grain | One row per order line — **9,994 rows × 21 columns** |
| Period | 2014-01-03 → 2017-12-30 |
| Coverage | 5,009 orders · 793 customers · 1,862 products · 3 categories / 17 sub-categories · 4 regions · 3 segments |
| Totals | **Sales $2,297,200.86** · **Profit $286,397.02** (12.47% margin) · 37,873 units |

Data-quality handling (documented, not hidden):
- Dates parsed to datetime; measures coerced to numeric — no nulls in the source sheet.
- The date dimension is generated in M (`List.Dates` from min→max order date), so it always spans the data instead of a hardcoded range.
- `Sales Last Year` / `YoY Growth %` are year-grain (documented): the date table is not marked as a calendar table, so the measures compare against the same period one calendar year earlier at year grain only.

## 🛠 Technologies

Power BI Developer Mode (PBIP) · TMDL · PBIR · `pbir` CLI · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
22_Executive_Sales_Dashboard/
├── Dataset/raw/superstore_orders.csv  # 9,994 order lines (CSV mirror)
├── ExecutiveSales.pbip                # Power BI project entry point
├── ExecutiveSales.SemanticModel/      # TMDL model (plain text)
│   └── definition/
│       ├── model.tmdl                 # refs, culture, data-access options
│       ├── database.tmdl              # compatibilityLevel 1550
│       ├── relationships.tmdl         # 3 relationships (GUID-named)
│       ├── expressions.tmdl           # DataPath M parameter
│       └── tables/                    # Orders (21 cols + 9 measures), Date, Customer, Product
├── ExecutiveSales.Report/             # PBIR report (plain text)
│   └── definition/pages/f4a8…/        # "Executive Dashboard": 10 visuals
├── src/
│   ├── data_loader.py                 # CSV load + typing + cardinality snapshot
│   ├── analysis.py                    # KPIs, YoY, region/sub-category/monthly rollups
│   ├── model_validator.py             # TMDL + PBIR parser and structural validator
│   └── visualization.py               # layout preview, star-schema ERD, annual chart
├── notebooks/project22_notebook.ipynb # (executed)
├── outputs/charts/                    # dashboard_layout, semantic_model_erd, annual_sales_margin
├── outputs/processed_data/            # sales_by_year, region_performance, top_subcategories, monthly_trend, kpis.json
├── outputs/reports/analysis_summary.md
├── tests/test_project.py              # 17 tests (data + TMDL + PBIR layers)
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Mirror** — copy sheet `Orders` from the source workbook to UTF-8 CSV so the repo is self-contained.
2. **Model (TMDL)** — `Orders` fact (21 columns) with an M partition reading the in-repo CSV mirror via `Csv.Document(File.Contents(DataPath))` (the `DataPath` parameter points at `Dataset/raw/superstore_orders.csv`); `Date` (generated calendar), `Customer`, `Product` dimensions; 3 one-to-many relationships; 9 measures (`Total Sales`, `Total Profit`, `Profit Margin %`, `Total Orders`, `Total Quantity`, `Avg Order Value`, `Avg Discount`, `Sales Last Year`, `YoY Growth %`).
3. **Report (PBIR)** — one page, 1280×720: title banner, 4 KPI cards, monthly dual-axis trend (sales + profit), sub-category bar, regional detail table, segment donut, category slicer. Every field binding written as `role:Table.Field` and checked against the model.
4. **Validate** — `pbir validate --all` (schema + field resolution + QA) and a Python validator that parses the TMDL/PBIR text directly: refs vs table files, partitions, relationship endpoints, unbound fields, canvas bounds, visual overlaps.
5. **Cross-check** — pandas reproduces every measure from the raw rows; 17 tests pin the published totals ($2,297,200.86 sales, $286,397.02 profit, 5,009 orders).

---

## 📈 Key Results (verified run output)

### Headline KPIs (pandas = DAX measures)
| KPI | Value |
|---|---:|
| Total Sales | $2,297,200.86 |
| Total Profit | $286,397.02 |
| Profit Margin | 12.47% |
| Total Orders | 5,009 |
| Avg Order Value | $458.61 |
| Avg Discount | 15.62% |

### Annual trend
| Year | Sales | Profit | Margin | YoY |
|---|---:|---:|---:|---:|
| 2014 | $484,247 | $49,544 | 10.23% | — |
| 2015 | $470,533 | $61,619 | 13.10% | −2.8% |
| 2016 | $609,206 | $81,795 | 13.43% | +29.5% |
| 2017 | $733,215 | $93,439 | 12.74% | +20.4% |

## 🔑 Key Findings

1. **Sales grew 51% over four years** to $733k in 2017 (+20.4% YoY), while margin recovered from 10.2% to a 13.4% peak in 2016.
2. **The margin swing is mix, not discounting** — average discount stayed flat near 15.6% every year.
3. **West leads** ($725k, 14.9% margin); **Central has the thinnest regional margin (7.9%)** — half of West's.
4. **Tables destroys value**: −$17.7k profit on $207k of sales (−8.6%); Bookcases also negative.
5. **Copiers (37.2% margin) and Accessories (25.1%)** carry profitability; Phones/Chairs carry scale.

## 💼 Business Recommendations

1. Open `ExecutiveSales.pbip` in Power BI Desktop for the live dashboard; use the category slicer for segment-level reviews.
2. Investigate Central region pricing/discounting — its 7.9% margin drags the total.
3. Exit or reprice the Tables sub-category; it is structurally unprofitable.
4. Protect Copiers/Accessories margin — they are the profit engine behind modest revenue.
5. Extend the model (mark a calendar table, add target-vs-actual) before adding more pages.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\06_Power_BI_Dashboards\22_Executive_Sales_Dashboard
python -m pip install --user -r requirements.txt
```

Optional (report authoring/validation CLI used to build the PBIR files):

```powershell
python -m pip install --user pbir
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/project22_notebook.ipynb"
pbir validate "ExecutiveSales.Report" --all     # optional: official report validation
```

Open `ExecutiveSales.pbip` in Power BI Desktop (requires Power BI Desktop with developer-mode PBIP support).

## 📋 Results

- **17 tests pass** across three layers: dataset totals/cardinality, TMDL structure (tabs, partitions, measure DAX + format strings, relationship endpoints, `DataPath` usage), and PBIR (schemas, theme file, layout bounds, zero overlaps, all 16 bindings resolve to model fields).
- `pbir validate --all` → **valid, 0 errors, 0 warnings** (10 visuals, 24 field references checked).
- Notebook executes end-to-end (14 code cells, 0 errors).
- Charts: `dashboard_layout.png` (report footprint), `semantic_model_erd.png` (star schema), `annual_sales_margin.png`.

## ⚠️ Limitations

- The Sample Superstore dataset is a teaching dataset, not a live warehouse — refresh means re-mirroring the workbook.
- `Sales Last Year` / `YoY Growth %` are year-grain comparisons (the date table is not marked as a calendar table), so month-level YoY would need `DATEADD` after marking dates.
- The Python validator parses TMDL text with a purpose-built parser — it catches structural regressions but is not a full TMDL grammar (the official check is `pbir validate` / opening in Power BI Desktop).
- Power BI Desktop is required to *render* the report; this repo proves structure and data correctness, not pixel output.

## 🚀 Future Improvements

- Mark the Date table as a calendar table and move YoY measures to `DATEADD` for period-correct comparisons.
- Add a second page (drill-through by customer/product) and bookmarks for exec vs analyst views.
- Target-vs-actual measures with a budget table.
- Publish to Fabric via `pbir deploy` and schedule model refresh.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
