<div align="center">

# 🛍️ Customer Purchase Analysis

### An Excel analytics project on 3,900 customer purchases — segments, product categories, discounts, subscriptions and payment behaviour, delivered as an interactive dashboard and validated with SQL.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 02 of the 50-project portfolio. It analyses 3,900 purchases ($233,081) from the public Shopping Trends dataset and answers who buys, what sells, and whether discounts and subscriptions change spending.

## 🎯 Business Problem

The business lacks a consolidated view of its customers:

- Which products and categories drive revenue?
- Which customer segments matter?
- Do discounts or subscriptions increase the average basket?
- Where should marketing and retention budget go?

## 🎯 Objectives

- Validate and prepare the purchase data.
- Build an interactive Excel dashboard (KPIs, pivot charts, slicers).
- Reconcile every KPI with SQL.
- Document insights and recommendations.

## ❓ Business Questions

1. What is total purchase value and the average basket?
2. Which category, state and payment method lead?
3. How do gender, age and subscription split the base?
4. Does discounting lift the basket or the rating?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/shopping_trends.csv` |
| Source | Kaggle public *Shopping Trends* dataset |
| Records | 3,900 × 18 |
| Missing / duplicates | 0 / 0 |
| Total purchase value | $233,081 |
| Unique customer IDs | 3,900 (one purchase per ID) |

> Honest caveat: `Customer ID` is unique per row, so "unique customers" = "purchases" here; the dashboard does not claim otherwise.

## 🛠 Technologies

Python (pandas) · Microsoft Excel (tables, PivotTables, PivotCharts, slicers) · SQL (DuckDB).

## 📁 Folder Structure

```text
02_Customer_Purchase_Analysis/
├── Dataset/        # raw + cleaned CSV, quality summary
├── Excel/          # Customer_Purchase_Analysis.xlsx
├── Python/         # 01_prepare_data.py
├── SQL/            # 3 validated query files
├── Scripts/        # run_sql_checks.py
├── Screenshots/    # 9 dashboard charts
├── Reports/        # Customer_Purchase_Insights.md
└── README.md
```

Workbook sheets: `Raw_Data` → `Cleaned_Data` (with derived `Age Group`) → `PivotTables` (9 pivots, one cache) → `Dashboard`.

## 🧹 Data Cleaning

No defects found: 0 missing values, 0 duplicates, all categorical domains valid, amounts 20–100. The preparation script re-validates every check and derives the `Age Group` column (`18-25 … 56+`). Raw file preserved.

## 🔬 Methodology

Pandas validation → Excel dashboard on a shared pivot cache → independent SQL recomputation of every KPI.

| KPI | Excel | SQL | Match |
|---|---|---|---|
| Purchase value | $233,081 | 233,081 | ✅ |
| Purchases | 3,900 | 3,900 | ✅ |
| Avg purchase | $59.76 | 59.76 | ✅ |
| Avg rating | 3.75 | 3.75 | ✅ |
| Subscription rate | 27.0% | 27.0% | ✅ |
| Discount rate | 43.0% | 43.0% | ✅ |

## 📊 KPIs

Total purchase value · purchases · average purchase · average rating · subscription rate · discount rate.

## 📈 Dashboard Features

9 charts (category, gender, age group, top-15 states, season, payment, frequency, subscription, discount) and 3 slicers (Gender, Season, Category) filtering all 9 pivots.

## 🔑 Key Findings

1. **Clothing = 44.7%** of revenue ($104,264); Outerwear only 7.9%.
2. **Male = 68%** of purchases, but average baskets are nearly equal ($59.54 vs $60.25).
3. **Discounts don't lift the basket** ($59.28 with vs $60.13 without) nor the rating (3.74 vs 3.76) despite 43% usage.
4. **Subscription is not tied to spend** ($59.49 vs $59.87) at a 27% subscription rate.
5. **56+ is the largest age segment** by value ($65,256); average basket is flat across ages (~$59–61).

## 💼 Business Recommendations

1. Protect the Clothing assortment; rationalise Outerwear.
2. Redesign discounts as targeted, tested promotions instead of blanket ones.
3. Investigate the female segment (32% of purchases) for growth.
4. Treat subscription as a retention lever, not a basket lever.
5. Deploy the dashboard with the 3 slicers for self-service category/season questions.

## 📸 Screenshots

`Screenshots/01..09_*.png`.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\01_Excel_Data_Analysis\02_Customer_Purchase_Analysis
python -m pip install --user pandas duckdb openpyxl
```

## ▶️ Execution

```powershell
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```

## 📋 Results

All six dashboard KPIs reconcile exactly with SQL; workbook tables total $233,081.

## ⚠️ Limitations

- The dataset has no dates, so no trend or cohort analysis is possible.
- Purchase amounts are near-uniform (synthetic-looking public data) — treat segment differences as methodology, not market truth.
- Descriptive associations only; no experiment was run.

## 🚀 Future Improvements

- Add a date dimension if a transactional dataset is used.
- Power BI companion dashboard (Project 22).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
