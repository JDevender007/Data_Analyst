<div align="center">

# 📦 Inventory Analysis Dashboard

### SKU-level inventory intelligence on 1M+ real retail transactions — ABC/XYZ classification, safety stock, reorder points, EOQ and dead-stock detection, delivered as an interactive Excel dashboard.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20NumPy-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 About

Inventory Analysis Dashboard is Project 03 of my 50-project Data Analyst portfolio. It takes the UCI **Online Retail II** dataset (1,067,371 real transaction lines from a UK online retailer, Dec 2009 – Dec 2011) and turns it into an inventory decision layer: which SKUs deserve capital, which are dead, and how much safety stock each one needs.

Every headline number is cross-checked twice: the Python inventory model and an independent SQL implementation must agree.

---

## 🎯 Business Problem

The retailer records every sale but has no inventory view:

- Which 20% of SKUs generate 80% of revenue (and which tail ties up capital)?
- Which high-value products have erratic demand and risk stocking out?
- How many SKUs are dead stock?
- How much safety stock and what reorder point does each SKU need?

Without these answers, buying decisions are guesses and warehouse space is wasted.

---

## 🎯 Objectives

- Clean 1M+ raw transaction rows into an analysis-ready dataset.
- Build a SKU-level inventory master (demand statistics, ABC/XYZ, safety stock, reorder point, EOQ, dead stock).
- Deliver an interactive Excel dashboard with KPIs, pivot charts and slicers.
- Validate the model independently with SQL.
- Document assumptions and business recommendations.

---

## 📊 Dataset Information

| Property | Value |
|---|---|
| Dataset | Online Retail II |
| Source | UCI Machine Learning Repository, ID 502 |
| URL | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| Direct download | https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip |
| File | `online_retail_ii.zip` → `online_retail_II.xlsx` (2 sheets) |
| Raw records | 1,067,371 transaction lines |
| Columns | 8 |
| Period | 2009-12-01 → 2011-12-09 |
| License | CC BY 4.0 (UCI) |

### Data Dictionary

| Column | Type | Description |
|---|---|---|
| Invoice | text | Invoice number ("C" prefix = cancellation) |
| StockCode | text | Product (SKU) code |
| Description | text | Product name |
| Quantity | int | Units per line (negative = return) |
| InvoiceDate | datetime | Transaction timestamp |
| Price | float | Unit price (GBP) |
| Customer ID | int | Customer number (missing for guest orders) |
| Country | text | Customer country |

---

## 🛠 Technologies Used

- **Python** — pandas, NumPy (cleaning and inventory model)
- **SQL** (DuckDB dialect) — independent validation of KPIs, ABC classes and dead stock
- **Microsoft Excel** — SKU master table, PivotTables, PivotCharts, slicers, KPI dashboard

---

## ✨ Features

- Cleaning pipeline with a documented quality summary (duplicates, cancellations, non-product codes, invalid rows)
- SKU inventory master: 4,737 SKUs × 26 metrics
- ABC classification (80/95% revenue cut-offs) and XYZ classification (demand CV)
- Safety stock, reorder point and EOQ per SKU with explicit assumptions
- Dead-stock detection (no sales for 180 days)
- Excel dashboard: 6 KPI cards, 9 charts, 3 slicers filtered across all pivot charts
- SQL validation suite that reproduces the KPIs and classifications

---

## 📁 Project Structure

```text
03_Inventory_Analysis_Dashboard/
├── Dataset/
│   ├── online_retail_ii.zip
│   ├── online_retail_II.xlsx
│   ├── cleaned_transactions.csv
│   ├── inventory_master.csv
│   ├── monthly_demand.csv
│   ├── abc_xyz_summary.csv
│   └── data_quality_summary.txt
├── Excel/
│   └── Inventory_Analysis_Dashboard.xlsx
├── Python/
│   ├── 01_clean_transactions.py
│   └── 02_build_inventory_master.py
├── SQL/
│   ├── 01_kpi_reconciliation.sql
│   ├── 02_abc_classification.sql
│   └── 03_dead_stock.sql
├── Scripts/
│   └── run_sql_checks.py
├── Screenshots/
│   └── 01..09_*.png
├── Reports/
│   └── Inventory_Insights_Report.md
└── README.md
```

### Workbook sheets

| Sheet | Purpose |
|---|---|
| `SKU_Master` | 4,737-SKU inventory table (`SKU_Inventory`) |
| `ABC_XYZ` | Segment summary matrix |
| `Monthly_Demand` | Monthly units / revenue / orders |
| `PivotTables` | Dashboard pivot workspace (7 pivots, one shared cache) |
| `Dashboard` | KPI cards, 3 slicers, 9 charts |

---

## ⚙️ Environment Setup

Requirements: Windows, Excel 2016+, Python 3.10+.

```powershell
cd D:\Projects\Data_Analyst\03_Inventory_Analysis_Dashboard
python -m pip install --user pandas numpy duckdb openpyxl
```

---

## ▶️ Execution Instructions

```powershell
# 1. Download the dataset (once)
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip" -OutFile "Dataset\online_retail_ii.zip"

# 2. Clean the transactions (~1M rows, a few minutes)
python Python\01_clean_transactions.py

# 3. Build the SKU inventory master
python Python\02_build_inventory_master.py

# 4. Validate with SQL
python Scripts\run_sql_checks.py
```

Then open `Excel\Inventory_Analysis_Dashboard.xlsx` and use the slicers on `Dashboard`.

---

## 🧹 Data Cleaning Process

From the 1,067,371 raw lines:

| Step | Rows removed |
|---|---:|
| Exact duplicates | 34,335 |
| Cancellations / returns (kept aside, excluded from demand) | 19,104 |
| Missing StockCode/Description | 4,275 |
| Non-product codes (postage, fees, adjustments, gifts) | 4,444 |
| Quantity ≤ 0 or Price ≤ 0 | 1,727 |

**Result: 1,003,486 clean demand lines** (£19,675,940.59 revenue, 11,188,234 units). The raw file is never modified.

---

## 🔬 Analysis Methodology

- **ABC** on revenue with cumulative-share cut-offs at 80% (A) and 95% (B).
- **XYZ** on the coefficient of variation of monthly demand (X ≤ 0.5, Y ≤ 1.0, Z > 1.0), zero months included.
- **Safety stock** = z · σ_daily · √lead time, with lead time 30 days, 95% service (z = 1.65).
- **Reorder point** = μ_daily · lead time + safety stock.
- **EOQ** = √(2·D·S / (H·C)) with order cost £50 and 20% annual holding rate.
- **Dead stock** = no sale in the final 180 days.
- **Validation:** the same ABC, dead-stock and KPI numbers are recomputed in SQL.

| Check | Python model | SQL | Match |
|---|---|---|---|
| Total revenue (GBP) | 19,675,940.59 | 19,675,940.59 | ✅ |
| Total units | 11,188,234 | 11,188,234 | ✅ |
| SKUs | 4,737 | 4,737 | ✅ |
| ABC A / B / C SKUs | 1,030 / 1,264 / 2,443 | 1,030 / 1,264 / 2,443 | ✅ |
| Dead-stock SKUs | 1,365 | 1,365 | ✅ |

---

## 📈 Dashboard

Six KPI cards (revenue, SKUs, A-class SKUs, A-class revenue share, dead-stock SKUs, high-risk AZ SKUs), three slicers (ABC, XYZ, dead stock) filtering all pivot charts, and nine charts:

1. Revenue by ABC class
2. SKU count by ABC class
3. Revenue by demand variability (XYZ)
4. SKUs per ABC-XYZ segment
5. Active vs dead-stock SKUs
6. Top 10 SKUs by revenue
7. Top 10 SKUs by reorder point
8. Monthly revenue trend
9. Revenue share by ABC class

See `Screenshots/` for all nine.

---

## 🔑 Key Findings

1. **Classic Pareto confirmed** — 1,030 A-class SKUs (21.7%) generate £15.74M (80.0%); 2,443 C-class SKUs (51.6%) generate just £0.98M (5.0%).
2. **536 A-class SKUs are erratic (AZ)** — £6.05M of revenue sits in high-value SKUs with volatile demand, the biggest stockout risk.
3. **1,365 SKUs (28.8%) are dead stock** — no sales in the last 180 days.
4. **Demand is strongly seasonal** — monthly revenue peaks in October–November each year (£1.45M in Nov 2011) and bottoms out in February (£0.51M), consistent with pre-Christmas giftware buying.
5. **Top SKU:** 22423 Regency Cakestand 3 Tier at £330,590 (1.7% of all revenue).

Full detail: [`Reports/Inventory_Insights_Report.md`](Reports/Inventory_Insights_Report.md).

---

## 💼 Business Recommendations

1. Concentrate buying attention and forecasting effort on the 1,030 A-class SKUs.
2. For AZ SKUs, raise safety stock or negotiate shorter supplier lead times.
3. Liquidate the 1,365 dead-stock SKUs; they consume warehouse space and working capital.
4. Apply a long-tail policy (min-stock / on-demand) to the C class instead of regular reordering.
5. Build stock ahead of the October–November peak and wind down in Q1.

---

## 🎓 Learning Outcomes

- Handling 1M+ rows: memory-safe pandas patterns and a vectorised inventory model.
- Translating inventory-management theory (ABC/XYZ, ROP, safety stock, EOQ) into code with explicit assumptions.
- Building an Excel dashboard on a large SKU table with shared-cache pivots and connected slicers.
- Proving numbers independently with SQL window functions.

---

## 🚀 Future Improvements

- Add stock-on-hand and unit cost feeds to turn the model into a full replenishment (MRP) view.
- Forecast each SKU (Croston / seasonal models for intermittent demand) instead of using the mean.
- Automate the Excel refresh pipeline with Power Query.
- Add supplier lead-time variance per SKU when supplier data exists.

---

## 👨‍💻 Author

**Devender J**
Data Analyst • Python Developer • AI & Machine Learning Enthusiast

<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
