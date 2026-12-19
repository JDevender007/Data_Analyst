<div align="center">

# 💰 Financial Expense Analysis

### An Excel analytics project on 331,456 real public expense records (R$ 396.2M) from the Brazilian Chamber of Deputies, 2023–2024 — category mix, monthly trend, party/state/deputy/supplier concentration, outliers and negative adjustments, validated with SQL.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 05 of the 50-project portfolio (last of the Excel category). It turns a 43 MB public expenditure ledger into a decision dashboard: where the money goes by category, how spending evolves monthly, who concentrates it, and where the outliers and adjustments sit.

## 🎯 Business Problem

A public expense ledger is published as raw documents:

- Which expense categories consume the budget?
- Is spending stable across the year, and when does it peak?
- How concentrated is expenditure across deputies, parties, states and suppliers?
- How large are negative adjustments (refunds), and are they material?
- Which individual expenses are extreme outliers?

## 🎯 Objectives

- Clean and standardise the ledger with documented rules.
- Map 19 official expense types into readable categories.
- Deliver an Excel dashboard with KPIs, charts and slicers.
- Validate all KPIs with SQL.
- Document findings, caveats and recommendations.

## ❓ Business Questions

1. What is the total expenditure, and over how many records?
2. Which categories dominate the budget?
3. What is the monthly pattern?
4. Who and where is the money concentrated?
5. What does the outlier profile look like?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/expenses_raw.csv` (43 MB) |
| Source | Hugging Face: `itsalissonsilva/brazil-deputy-expenses` |
| URL | https://huggingface.co/datasets/itsalissonsilva/brazil-deputy-expenses |
| Origin | Brazilian Chamber of Deputies public portal (dadosabertos.camara.leg.br) |
| Raw records | 369,928 × 10 columns |
| Clean records | 331,456 |
| Period | 2023-01 → 2024-12 |
| Currency | BRL (R$) |
| License | Not stated on the mirror; public-sector disclosure data |

### Data Dictionary

| Column | Description |
|---|---|
| expense_id | Document id |
| deputy | Deputy name |
| party | Party abbreviation |
| state | Federative unit |
| year, month | Period |
| expense_type | 19 official Portuguese expense types |
| amount | Document amount (BRL; negative = refund/adjustment) |
| supplier | Supplier name |
| supplier_doc | Supplier CNPJ/CPF (missing in 71,506 rows) |

### Data quality observations

- 38,472 exact duplicate rows removed (identical id and values).
- 14,110 negative amounts kept (refunds/adjustments) and reported explicitly.
- 71,506 missing supplier documents → "Not informed".
- UTF-8 text with accented Portuguese names preserved.

## 🛠 Technologies

Python (pandas) · Microsoft Excel (tables, PivotTables, PivotCharts, slicers) · SQL (DuckDB).

## 📁 Folder Structure

```text
05_Financial_Expense_Analysis/
├── Dataset/        # raw 43MB CSV, cleaned CSV, quality summary
├── Excel/          # Financial_Expense_Analysis.xlsx
├── Python/         # 01_prepare_data.py
├── SQL/            # 3 validated query files
├── Scripts/        # run_sql_checks.py
├── Screenshots/    # 9 dashboard charts
├── Reports/        # Financial_Expense_Insights.md
└── README.md
```

Workbook sheets: `Raw_Sample` (5,000 raw rows) → `Cleaned_Data` (`Expenses_Cleaned` table) → `PivotTables` (8 pivots, one cache) → `Dashboard`.

## 🔬 Methodology

Pandas cleaning + keyword-based category mapping → Excel dashboard on a shared pivot cache → independent SQL recomputation of KPIs, category/month totals and concentration rankings.

| KPI | Excel | SQL | Match |
|---|---|---|---|
| Records | 331,456 | 331,456 | ✅ |
| Total expenses | R$ 396,230,490 | 396,230,490.18 | ✅ |
| Avg expense | R$ 1,195.42 | 1,195.42 | ✅ |
| Largest expense | R$ 209,948 | 209,948 | ✅ |
| Negative adjustments | 14,110 | 14,110 | ✅ |
| Most negative | −R$ 6,683.44 | −6,683.44 | ✅ |

## 📊 KPIs

Total expenses · records · average expense · largest expense · negative adjustments · most negative.

## 📈 Dashboard Features

9 charts (category, monthly trend, top-10 states, parties, deputies, suppliers, record mix, by year, category share) and 3 slicers (Expense Category, State, Party) filtering all 8 pivots.

## 🔑 Key Findings

1. **R$ 396.2M** across 331,456 records over 24 months.
2. **Publicity dominates: R$ 165.0M (41.6%)**, then Vehicle rental R$ 70.8M (17.9%), Air travel and Office support R$ 54.7M / 54.6M (13.8% each).
3. **Fuel is the most frequent expense** (116,573 records) but only 9.1% of value.
4. **December is the peak month in both years** (R$ 22.4M), January the lowest (2023-01 is a partial month: 710 records).
5. **Party concentration:** PL R$ 67.1M, PT R$ 56.1M, UNIÃO R$ 44.9M.
6. **Deputy totals are close** (R$ 1.13–1.19M top 10) and reflect the monthly expense-quota ceiling rather than misbehaviour.
7. 14,110 negative adjustments (refunds) net out; largest single expense R$ 209,948.

## 💼 Business Recommendations

1. Audit the Publicity category first (41.6% of spend).
2. Control vehicle-rental contracts (17.9%).
3. Review suppliers with the largest aggregate amounts.
4. Monitor negative adjustments as a refund-quality indicator.
5. Investigate month-end/December peaks for planning and cash management.

## 📸 Screenshots

`Screenshots/01..09_*.png`.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\01_Excel_Data_Analysis\05_Financial_Expense_Analysis
python -m pip install --user pandas duckdb openpyxl
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/datasets/itsalissonsilva/brazil-deputy-expenses/resolve/main/despesas_deputados_2023_2024.csv" -OutFile "Dataset\expenses_raw.csv"
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```

## 📋 Results

Every dashboard KPI reproduces exactly in SQL; category, monthly and concentration tables match between Excel and DuckDB.

## ⚠️ Limitations

- Expense data only (no income/budget baseline in the source).
- Category mapping is keyword-based and documented in the script.
- Negative adjustments are kept (they net out) rather than excluded.
- Public disclosure data can contain reporting artefacts; no inference about individuals is made.

## 🚀 Future Improvements

- Budget vs actual if the official budget data is joined.
- Supplier-level drill-down with CNPJ enrichment.
- Power BI companion (Project 24).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
