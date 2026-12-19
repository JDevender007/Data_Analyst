<div align="center">

# 📦 Inventory Analysis Dashboard

### An Excel inventory analytics project on 5,036 store-product records ($652.4M inventory value) — stock status, ABC classification, restock ageing, regional performance and top products, validated with SQL.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 03 of the 50-project portfolio. It turns a retail inventory extract into a decision dashboard: which records are overstocked, understocked or healthy, which products carry the most capital, and which regions turn stock slowest.

## 🎯 Business Problem

- Where is inventory capital concentrated, and where is it idling?
- Which products/stores risk stockouts, and which are overstocked?
- Which regions have the slowest turnover?
- How stale is the restocking process?

## 🎯 Objectives

- Establish a clean, documented inventory table.
- Classify stock status, price bands and ABC classes.
- Deliver an interactive Excel dashboard.
- Validate every KPI with SQL.
- Document findings and recommendations.

## ❓ Business Questions

1. What is the total inventory value, and how many units are in stock vs sold?
2. How many records are overstocked / understocked / healthy?
3. Which products and regions carry the capital?
4. How old are restocks, and which price bands hold value?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/inventory_data.csv` |
| Source | Hugging Face: `Johnygiya/Walmart_inventory_2024` |
| URL | https://huggingface.co/datasets/Johnygiya/Walmart_inventory_2024 |
| Records | 5,100 rows × 8 columns |
| Columns | store_id, store_name, region, product_id, inventory_level, units_sold, price, last_restock_date |
| Period | 2024-11-01 → 2024-12-31 |
| License | Not stated on the dataset card (treated as public sample data) |

### Data quality observations (documented, not hidden)

- `inventory_level` missing in 53 rows and **negative** in 11 rows → 64 records excluded.
- `store_id` is unique on every row and `store_name` has 4,571 distinct values for 5,100 rows: **neither is a usable store key**, so store-level analysis is reported at **region** level and each row is treated as a store-product record.
- 0 duplicate rows.

## 🛠 Technologies

Python (pandas) · Microsoft Excel (tables, PivotTables, PivotCharts, slicers) · SQL (DuckDB).

## 📁 Folder Structure

```text
03_Inventory_Analysis_Dashboard/
├── Dataset/        # raw CSV, cleaned CSV, quality summary
├── Excel/          # Inventory_Analysis_Dashboard.xlsx
├── Python/         # 01_prepare_data.py
├── SQL/            # 3 validated query files
├── Scripts/        # run_sql_checks.py
├── Screenshots/    # 9 dashboard charts
├── Reports/        # Inventory_Insights_Report.md
└── README.md
```

Workbook sheets: `Raw_Data` → `Cleaned_Data` (`Inventory_Cleaned` table with derived columns) → `PivotTables` (9 pivots, one cache) → `Dashboard`.

### Derived columns

`inventory_value` (level × price) · `stock_to_sales_ratio` · `stock_status` (Understock < 1 ≤ Healthy ≤ 3 < Overstock) · `days_since_restock` · `restock_age_band` · `price_band` · `abc` (product-level Pareto on inventory value).

## 🔬 Methodology

Pandas preparation (validation, exclusions, derivations, ABC) → Excel dashboard on a shared pivot cache → independent SQL recomputation of KPIs, ABC and regional tables.

| KPI | Excel | SQL | Match |
|---|---|---|---|
| Records | 5,036 | 5,036 | ✅ |
| Inventory value | $652,394,185 | 652,394,185.46 | ✅ |
| Units in stock | 2,586,975 | 2,586,975 | ✅ |
| Units sold | 1,252,744 | 1,252,744 | ✅ |
| Overstock records | 1,737 | 1,737 | ✅ |
| Understock records | 1,161 | 1,161 | ✅ |
| ABC product counts | 320 / 110 / 70 | 320 / 110 / 70 | ✅ |

## 📊 KPIs

Total inventory value · records · units in stock · units sold · overstock records · understock records.

## 📈 Dashboard Features

9 charts (region value, region units sold, status mix, status value, top-10 products by value, top-10 by units sold, restock age, price band, ABC) and 3 slicers (Region, Stock Status, Price Band) filtering all 9 pivots.

## 🔑 Key Findings

1. **$652.4M inventory value** across 5,036 records; 2.59M units in stock vs 1.25M sold (aggregate stock-to-sales ≈ 2.07).
2. **34.5% of records are overstocked** (1,737), 23.0% understocked (1,161), 42.4% healthy (2,138).
3. **ABC concentration:** 320 products (64% of products) carry 80% of inventory value ($521.6M); 70 C-class products carry 5% ($32.8M).
4. **Region:** North holds the most value ($172.5M); South turns slowest (avg ratio 9.10 vs 6.31 West).
5. Per-record average ratio (7.38) far exceeds the aggregate (2.07) — a long tail of low-turnover records.

## 💼 Business Recommendations

1. Review the 1,737 overstock records for clearance or rebalancing.
2. Replenish the 1,161 understock records first (stockout risk).
3. Anchor cycle counts on the 320 A-class products (80% of value).
4. Investigate turnover in the South region.
5. Fix source data capture: real store keys and non-negative stock.

## 📸 Screenshots

`Screenshots/01..09_*.png`.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\01_Excel_Data_Analysis\03_Inventory_Analysis_Dashboard
python -m pip install --user pandas duckdb openpyxl
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/datasets/Johnygiya/Walmart_inventory_2024/resolve/main/inventory_data.csv" -OutFile "Dataset\inventory_data.csv"
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```

## 📋 Results

All dashboard KPIs and the ABC classification reconcile exactly between Python, Excel and SQL.

## ⚠️ Limitations

- No unit cost per record beyond price; inventory value uses selling price as a proxy for value.
- Store identifiers unusable → no store-level analysis.
- Synthetic-style sample data with messy keys; findings demonstrate the workflow.
- Stock status thresholds (1 and 3) are analytical choices, documented.

## 🚀 Future Improvements

- Real store/product dimensions and cost data.
- Days-of-supply per SKU with lead-time data.
- Power BI companion dashboard (Project 26).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
