<div align="center">

# 🛍️ Customer Purchase Analysis

### An interactive Excel analytics project on 3,900 retail transactions — customer segmentation, product performance, purchase behaviour, KPIs and a pivot-driven dashboard.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Data%20Analysis-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![PivotTables](https://img.shields.io/badge/PivotTables-PivotCharts-blue?style=for-the-badge)
![Slicers](https://img.shields.io/badge/Slicers-Interactive-orange?style=for-the-badge)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 About

Customer Purchase Analysis is Project 02 of my 50-project Data Analyst portfolio. It turns a raw customer shopping dataset (3,900 transactions, 18 attributes) into a business-ready Excel workbook: a cleaned data table, customer / product / purchase analyses, a pivot workspace, and an interactive dashboard with 9 pivot charts, 4 connected slicers and 6 KPI cards.

Every headline number is independently re-computed with SQL (DuckDB) so the workbook and the report can be trusted, not just admired.

---

## 🎯 Business Problem

A retail business records every customer purchase but stores it as a flat transaction file. Management cannot answer basic questions:

- Which customer groups and product categories actually drive revenue?
- Does discounting increase what customers spend?
- Are subscriptions or payment methods associated with larger baskets?
- How concentrated is revenue across 25 products and 50 states?

Without a structured analysis layer, pricing, assortment and promotion decisions are guesses.

---

## 🎯 Objectives

- Build a clean, analysis-ready data table from the raw transactions.
- Segment customers by gender, age group, subscription status and purchase frequency.
- Measure category and item-level performance and revenue concentration.
- Quantify the impact of discounts, seasons and payment methods.
- Deliver an interactive Excel dashboard with KPIs, slicers and pivot charts.
- Validate every KPI with SQL before publishing any insight.
- Document findings and recommendations.

---

## 📊 Dataset Information

| Property | Value |
|---|---|
| File | `Dataset/shopping_trends.csv` |
| Source | Kaggle — the widely used public *Shopping Trends* customer dataset |
| Records | 3,900 purchases |
| Columns | 18 |
| Missing values | 0 |
| Duplicate records | 0 |
| Total purchase value | $233,081 |
| License | Public dataset (see Kaggle listing for terms) |

> The exact Kaggle listing URL is not reproduced here because it could not be verified offline; search Kaggle for "Shopping Trends dataset" (`shopping_trends.csv`).

### Data Dictionary

| Column | Type | Description |
|---|---|---|
| Customer ID | int | Customer identifier (1–3900) |
| Age | int | Customer age (18–70) |
| Gender | text | Male / Female |
| Item Purchased | text | Product name (25 items) |
| Category | text | Clothing / Accessories / Footwear / Outerwear |
| Purchase Amount (USD) | int | Basket value (20–100) |
| Location | text | US state (50) |
| Size | text | S / M / L / XL |
| Color | text | Product colour (25) |
| Season | text | Winter / Spring / Summer / Fall |
| Review Rating | float | 2.5 – 5.0 |
| Subscription Status | text | Yes / No |
| Shipping Type | text | 6 methods |
| Discount Applied | text | Yes / No |
| Promo Code Used | text | Yes / No |
| Previous Purchases | int | Historic purchase count |
| Payment Method | text | 6 methods |
| Frequency of Purchases | text | 7 frequencies |
| **Age Group** *(derived)* | text | 18-25 / 26-35 / 36-45 / 46-55 / 56+ (Excel formula column) |

---

## 🛠 Technologies Used

- **Microsoft Excel** — tables, formulas, PivotTables, PivotCharts, slicers, dashboard design
- **Excel Power Query** — data loading and cleaning
- **SQL (DuckDB dialect)** — independent KPI reconciliation and segment analysis
- **Python** (`Scripts/run_sql_checks.py`) — reproducible SQL runner

---

## ✨ Features

- Cleaned table with a derived **Age Group** column
- 6 KPI cards: total purchase value, customers, average purchase, average rating, subscription rate, discount rate
- 9 pivot charts on a single shared pivot cache
- 4 slicers (Gender, Season, Category, Subscription Status) connected to **all 9** pivot charts
- Top-15 state ranking (instead of an unreadable 50-state chart)
- Dedicated `PivotTables` workspace sheet
- SQL validation suite (5 files, 11 queries) that reconciles the workbook
- Business insights report

---

## 📁 Project Structure

```text
02_Customer_Purchase_Analysis/
├── Dataset/
│   └── shopping_trends.csv
├── Excel/
│   └── Customer_Purchase_Analysis.xlsx
├── SQL/
│   ├── 01_kpi_reconciliation.sql
│   ├── 02_customer_segments.sql
│   ├── 03_product_performance.sql
│   ├── 04_purchase_behavior.sql
│   └── 05_data_quality.sql
├── Scripts/
│   └── run_sql_checks.py
├── Screenshots/
│   ├── 01_Purchase_Value_by_Category.png
│   ├── 02_Customers_by_Gender.png
│   ├── 03_Purchase_Value_by_Age_Group.png
│   ├── 04_Top15_States_by_Purchase_Value.png
│   ├── 05_Purchase_Value_by_Season.png
│   ├── 06_Customers_by_Payment_Method.png
│   ├── 07_Purchase_Value_by_Frequency.png
│   ├── 08_Customers_by_Subscription.png
│   └── 09_Purchase_Value_vs_Discount.png
├── Reports/
│   └── Business_Insights_Report.md
└── README.md
```

### Workbook sheets

| Sheet | Purpose |
|---|---|
| `Raw_Data` | Original transactions as an Excel table (`Customer_Purchases`) |
| `Cleaned_Data` | Cleaned table + derived `Age Group` (`Customer_Purchases6`) |
| `Customer_Analysis` | Customer-level and segment PivotTables |
| `Product_Analysis` | Category and item PivotTables + product chart |
| `Purchase_Analysis` | Payment, discount and season PivotTables |
| `PivotTables` | Dashboard pivot workspace (9 pivots, one shared cache) |
| `Dashboard` | KPI cards, 4 slicers, 9 pivot charts |

---

## ⚙️ Environment Setup

Requirements: Windows, Microsoft Excel (2016+), Python 3.10+.

```powershell
# 1. Clone the repository
git clone https://github.com/JDevender007/Data_Analyst.git
cd Data_Analyst\02_Customer_Purchase_Analysis

# 2. Install the SQL runner dependencies (shared Python environment)
python -m pip install --user duckdb pandas
```

No virtual environment is required; packages go to the shared user site-packages.

---

## ▶️ Execution Instructions

**Excel workbook**

1. Open `Excel/Customer_Purchase_Analysis.xlsx` in Excel.
2. Start on `Dashboard`; use the slicers to filter by Gender, Season, Category or Subscription Status.
3. Data → Refresh All to recalculate pivots after changing `Cleaned_Data`.

**SQL validation**

```powershell
cd 02_Customer_Purchase_Analysis
python Scripts\run_sql_checks.py
```

The runner loads the CSV into an in-memory DuckDB view `shopping_trends` and executes every file in `SQL/`, printing each result set.

---

## 🧹 Data Cleaning Process

1. Loaded the CSV with Power Query / the DuckDB `read_csv_auto` parser.
2. Verified 18 columns, 3,900 rows; no missing values and no duplicate records (`SQL/05_data_quality.sql`).
3. Checked numeric ranges (Age 18–70, Purchase Amount 20–100, Rating 2.5–5.0) and categorical domains.
4. Standardised column headers and types; loaded to an Excel table (`Customer_Purchases`).
5. Added the derived `Age Group` column with a structured-reference formula:
   `=IF([@Age]<=25,"18-25",IF([@Age]<=35,"26-35",IF([@Age]<=45,"36-45",IF([@Age]<=55,"46-55","56+"))))`
6. Formatted currency columns in a locale-independent US format (`[$-409]$#,##0`).
7. Preserved the raw file untouched; all cleaning lives in `Cleaned_Data` / the SQL layer.

---

## 🔬 Analysis Methodology

- **Descriptive KPIs** on the full 3,900-record table (sum, count, averages, rates).
- **Segmentation** by gender, age group, subscription status and purchase frequency.
- **Product analysis** by category and item, including a cumulative-share (Pareto) check.
- **Behaviour analysis** by payment method, season, discount flag and state.
- **Cross-validation**: the same metrics computed with SQL and with the Excel PivotTables; results reconciled to the dollar.

| KPI | Excel dashboard | SQL (DuckDB) | Match |
|---|---|---|---|
| Total purchase value | $233,081 | 233,081 | ✅ |
| Customers | 3,900 | 3,900 | ✅ |
| Average purchase | $59.76 | 59.76 | ✅ |
| Average rating | 3.75 | 3.75 | ✅ |
| Subscription rate | 27.0% | 27.0% | ✅ |
| Discount rate | 43.0% | 43.0% | ✅ |

---

## 📈 Dashboard

Interactive dashboard with KPI cards, four slicers and nine pivot charts (see `Screenshots/`).

- KPI strip: Purchase Value · Customers · Avg Purchase · Avg Rating · Subscription Rate · Discount Rate
- Charts: Category, Gender, Age Group, Top-15 States, Season, Payment Method, Purchase Frequency, Subscription, Discount impact

---

## 🔑 Key Findings

1. **Clothing dominates revenue** — $104,264 (44.7%), followed by Accessories $74,200 (31.8%), Footwear $36,093 (15.5%) and Outerwear $18,524 (7.9%).
2. **Male customers make up 68% of purchases** (2,652 vs 1,248), but average baskets are almost identical ($59.54 vs $60.25).
3. **Discounts do not lift basket size** — average purchase is $59.28 with a discount vs $60.13 without, while 43% of purchases used one.
4. **No product concentration** — it takes 20 of 25 items to reach 80% of revenue; item totals sit in a narrow $7.5k–$10.4k band.
5. **Subscription is not tied to basket size** — subscribers average $59.49 vs $59.87 for non-subscribers; 27% subscribe.
6. **Seasonality is weak** — Fall has the highest average basket ($61.56), Summer the lowest ($58.41); totals differ by <8%.
7. **The 56+ age group is the largest segment** by revenue ($65,256 from 1,105 purchases).
8. **Montana leads the states** at $5,784 across 96 purchases; state revenue is fairly flat ($3.4k–$5.8k).
9. **Payment methods are evenly used** (612–677 purchases each) — no dominant channel.

Full detail and recommendations: [`Reports/Business_Insights_Report.md`](Reports/Business_Insights_Report.md).

---

## 💼 Business Recommendations

1. Protect the Clothing assortment (45% of revenue) and rationalise Outerwear SKUs (8%).
2. Re-test the discount policy: current discounts do not increase average basket size; move to targeted, tested promotions.
3. Investigate the female segment (32% of purchases) for growth potential in acquisition and assortment.
4. Treat subscription as a retention lever, not a basket-size lever, and monitor it as a KPI.
5. Deploy the dashboard with the four core slicers so category and season questions are answered self-service.

---

## 🎓 Learning Outcomes

- Designing an Excel workbook with separated raw / cleaned / analysis / pivot / dashboard layers.
- Building PivotCharts on a single shared pivot cache so slicers filter everything.
- Top-N pivot filtering and number-format control in Excel automation.
- Cross-validating spreadsheet KPIs with SQL instead of trusting them.
- Writing a reproducible analysis report from real query output.

---

## 🚀 Future Improvements

- Move the source pipeline to Power Query as a single documented query chain.
- Add a monthly/date dimension once transactional dates exist in the source.
- Rebuild the dashboard in Power BI as a companion deliverable (Project 22).
- Add automated screenshot capture of the dashboard to CI.
- Replace the legacy per-customer 3,900-row pivot with a customer segment summary.

---

## 👨‍💻 Author

**Devender J**
Data Analyst • Python Developer • AI & Machine Learning Enthusiast

<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
