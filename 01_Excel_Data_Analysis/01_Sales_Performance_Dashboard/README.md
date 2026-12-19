<div align="center">

# 📈 Sales Performance Dashboard

### An Excel analytics dashboard on 1,003,486 real retail sales lines (UCI Online Retail II) — revenue trends, seasonality, country and product performance, average order value, and weekday patterns, all validated with SQL.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Sales Performance Dashboard is Project 01 of the 50-project Data Analyst portfolio. It analyses two years of real transactions from a UK online retailer (£19.68M revenue, 39,568 invoices) and delivers an interactive Excel dashboard with 6 KPI cards, 9 charts and 3 slicers. Every headline number is reproduced independently in SQL.

## 🎯 Business Problem

The sales team has raw transactions but no single view of performance:

- How is revenue trending month to month, and when is the peak season?
- Which countries and products carry the business?
- What does a typical order look like, and how big are the outliers?
- Which weekdays concentrate sales activity?

## 🎯 Objectives

- Clean 1M+ transaction lines with documented rules.
- Build an invoice-grain dataset that reconciles exactly to source totals.
- Deliver an interactive Excel dashboard (KPIs, pivot charts, slicers).
- Validate every KPI with SQL.
- Document findings and recommendations.

## ❓ Business Questions

1. What is total revenue, and how many orders and units does it represent?
2. How seasonal is the business?
3. How concentrated is revenue by country and product?
4. What is the average order value, and what are the extreme orders?
5. Which weekdays carry the most activity?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Dataset | Online Retail II |
| Source | UCI ML Repository, ID 502 |
| URL | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| Direct download | https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip |
| Format | `online_retail_II.xlsx` inside a zip (2 yearly sheets) |
| Raw records | 1,067,371 lines |
| Clean records | 1,003,486 lines |
| Columns | Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country |
| Period | 2009-12-01 → 2011-12-09 |
| License | CC BY 4.0 (UCI) |

---

## 🛠 Technologies

- **Python / pandas** — cleaning and aggregation
- **Microsoft Excel** — tables, PivotTables, PivotCharts, slicers, dashboard
- **SQL / DuckDB** — independent validation

---

## 📁 Folder Structure

```text
01_Sales_Performance_Dashboard/
├── Dataset/            # raw zip, cleaned transactions (gitignored), invoice/product extracts
├── Excel/              # Sales_Performance_Dashboard.xlsx
├── Python/             # 01_clean_data.py, 02_build_excel_data.py
├── SQL/                # 4 validated query files
├── Scripts/            # run_sql_checks.py
├── Screenshots/        # 9 dashboard chart images
├── Reports/            # Sales_Insights_Report.md
└── README.md
```

### Workbook sheets

| Sheet | Content |
|---|---|
| `Raw_Sample` | First 5,000 raw transaction rows (`Raw_Transactions` table) |
| `Invoice_Data` | 39,568 invoices (`Invoice_Data` table) — the dashboard's source |
| `Product_Data` | Top 100 products (`Product_Data` table) |
| `PivotTables` | 9 dashboard pivots on one shared cache |
| `Dashboard` | 6 KPI cards, 3 slicers, 9 charts |

---

## 🧹 Data Cleaning

From 1,067,371 raw lines: duplicates removed (34,335), cancellations/returns excluded (19,104), missing product identity (4,275), non-product codes such as postage/fees (4,444), invalid quantity/price (1,727). **Result: 1,003,486 clean sales lines.**

Rules are documented in `Python/01_clean_data.py`; the raw file is never modified.

---

## 🔬 Methodology

1. Pandas cleaning → `cleaned_transactions.csv`.
2. Invoice-level aggregation → `invoice_data.csv` (reconciled: revenue and units match the transaction total exactly).
3. Excel dashboard over the invoice table; pivots share one cache so slicers filter everything.
4. Independent SQL re-computation of KPIs, monthly sales, countries and products.

| KPI | Excel | SQL | Match |
|---|---|---|---|
| Total revenue | £19,675,941 | 19,675,940.59 | ✅ |
| Invoices | 39,568 | 39,568 | ✅ |
| Avg order value | £497.27 | 497.27 | ✅ |
| Total units | 11,188,234 | 11,188,234 | ✅ |
| Largest order | £168,469.60 | 168,469.60 | ✅ |

---

## 📊 KPIs

Total revenue · invoices · average order value · total units · largest order · average units per order.

## 📈 Dashboard Features

Nine charts: revenue by month, invoices by month, average order value by month, top-10 countries (revenue and invoices), revenue by weekday, invoices by weekday, revenue by year, top-10 products. Three slicers: Country, Month, Weekday.

---

## 🔑 Key Findings

1. **Clear Christmas seasonality**: November is peak (£1.44M in 2010, £1.45M in 2011) and February the trough (£508k in 2011).
2. **The UK carries the business**: £16.83M = 85.5% of revenue; next are EIRE (£625k) and the Netherlands (£550k).
3. **Top product**: 22423 Regency Cakestand 3 Tier, £330,590 across 3,918 orders.
4. **Wholesale outliers distort averages**: the largest invoice (£168,470) is one line of 80,995 units of a single product, versus a £497 average.
5. 22.6% of lines have no Customer ID (guest orders), limiting customer analysis.

## 💼 Business Recommendations

1. Plan stock and staffing around the Oct–Nov peak.
2. Grow the EU markets (EIRE, NL, DE) to reduce UK dependence.
3. Separate wholesale/B2B orders from retail when reporting averages.
4. Push customer-ID capture at checkout to enable customer analytics.
5. Review the Cakestand-style bestsellers for stock continuity.

---

## 📸 Screenshots

`Screenshots/01..09_*.png` (exported from the workbook).

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\01_Excel_Data_Analysis\01_Sales_Performance_Dashboard
python -m pip install --user pandas openpyxl duckdb
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip" -OutFile "Dataset\online_retail_ii.zip"
python Python\01_clean_data.py
python Python\02_build_excel_data.py
python Scripts\run_sql_checks.py
```

## 📋 Results

All dashboard KPIs reconcile with SQL to the cent; the Excel layer reproduces the full £19.68M exactly.

## ⚠️ Limitations

- Revenue only: the dataset has no cost data, so profit cannot be computed.
- Returns/cancellations are excluded rather than netted.
- 22.6% of lines lack a Customer ID.
- Two exact duplicate lines remain after the multi-key check (documented in `04_data_quality.sql`).

## 🚀 Future Improvements

- Profit analysis if cost data is added.
- Power Query refresh automation.
- Power BI companion dashboard (Project 22).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
