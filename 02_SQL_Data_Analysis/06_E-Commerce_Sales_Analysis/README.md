<div align="center">

# 🛒 E-Commerce Sales Analysis

### A complete SQL analytics project on the Olist Brazilian e-commerce database (99,441 orders, 112,650 items) — normalized schema design, 40+ business queries from basics to RFM cohorts and query-plan optimization, executed against SQLite.

![SQL](https://img.shields.io/badge/SQL-SQLite%20%7C%20MySQL%20%7C%20PostgreSQL-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-sqlite3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 06 is the first SQL project of the 50-project portfolio. It takes the public Olist e-commerce dataset, builds a clean 6-table database with primary/foreign keys and indexes, and answers a full set of business questions in SQL: revenue trends, customer retention, product concentration, payments, delivery quality and RFM segmentation.

## 🎯 Business Problem

An e-commerce marketplace has transactional data but no analytical layer:

- How does revenue evolve month to month, and which categories earn?
- Do customers come back? Who are the champions and who is at risk?
- How do payments and freight affect the business?
- Does late delivery hurt customer reviews?
- Which queries need indexes, and which quietly bypass them?

## 🎯 Objectives

- Design a normalized SQL schema with PK/FK constraints and indexes.
- Load and validate ~550k rows.
- Write basic → intermediate → advanced SQL (joins, CTEs, window functions).
- Build reusable views.
- Demonstrate index-aware query optimization with EXPLAIN QUERY PLAN.
- Document findings for a business audience.

## ❓ Business Questions

1. What period, volume and order statuses does the data cover?
2. What is the repeat purchase rate?
3. Which product categories dominate revenue, and how concentrated are they?
4. How seasonal is revenue, and how large is the freight burden?
5. How do RFM segments split the customer base?
6. Does delivery delay correlate with review scores?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Dataset | Olist Brazilian e-commerce public dataset |
| Source (used) | Hugging Face: `SuhasGholkar/olist-db` (`olist.sqlite`) |
| URL | https://huggingface.co/datasets/SuhasGholkar/olist-db |
| Original | Olist public dataset (Kaggle: olistbr/brazilian-ecommerce) |
| Tables used | customers, products, orders, order_items, payments, reviews |
| Rows loaded | 547,592 across 6 tables |
| Period | 2016-09 → 2018-10 |
| Currency | BRL |
| License | Public research dataset (Olist published it for research) |

`olist_geolocation` (1M rows) is intentionally excluded: customer state/city already exist in `customers`. The 199 MB source file and the generated database are gitignored and rebuilt by the scripts.

### Data Dictionary

See [`Documentation/data_dictionary.md`](Documentation/data_dictionary.md).

---

## 🛠 Technologies

- **SQLite** (project database; SQL is portable to MySQL/PostgreSQL, differences noted)
- **Python** (`sqlite3`) for loading and running the query library
- SQL concepts: SELECT, WHERE, GROUP BY, HAVING, JOINs, subqueries, CTEs, window functions (ROW_NUMBER, NTILE, LAG, running totals), views, indexes, EXPLAIN QUERY PLAN

---

## 📁 Folder Structure

```text
06_E-Commerce_Sales_Analysis/
├── Dataset/            # olist.sqlite source (gitignored)
├── Database/           # schema.sql + ecommerce.db (generated, gitignored)
├── SQL/                # 7 query files, documented statement by statement
│   ├── 01_basic_exploration.sql
│   ├── 02_customer_analysis.sql
│   ├── 03_product_analysis.sql
│   ├── 04_sales_analysis.sql
│   ├── 05_advanced_analytics.sql
│   ├── 06_views.sql
│   └── 07_query_optimization.sql
├── Scripts/            # 01_build_database.py, 02_run_queries.py
├── Documentation/      # data_dictionary.md
├── Reports/            # Ecommerce_SQL_Insights.md
└── README.md
```

---

## 🧹 Data Preparation

- Source copied table by table into the project database (no silent row loss; counts verified per table).
- Columns renamed to a consistent style (`purchase_ts`, `score`, `category_en`).
- `PRAGMA integrity_check` = ok; 0 orders without a customer.
- Known source artefacts: partial edge months (2016-09/12 and 2018-09 have 1–2 orders) and 8 delivered orders missing a delivery timestamp.

## 🔬 Methodology

1. Inventory the data (`01_basic_exploration.sql`).
2. Answer business questions per domain (customer, product, sales).
3. Apply advanced techniques (RFM, cohort, Pareto, ranking).
4. Package logic into views.
5. Study query plans and rewrite index-unfriendly predicates.

---

## 📈 Key Results (from actual query output)

| Question | Result |
|---|---|
| Orders analysed | 99,441 (97.0% delivered) |
| Repeat purchase rate | **3.12%** (2,997 of 96,096 customers) |
| Top category | health_beauty, R$ 1,258,681 (9.3% of item revenue) |
| Peak month | 2017-11, R$ 1,003,862 (Black Friday) |
| Freight burden | R$ 2,251,910 = **16.6%** of item value |
| Late deliveries | 7,827 late (avg 31.5 days) vs 88,649 on time (10.9 days) |
| Review score by lateness | **4.29** on time · **3.18** 1–7 days late · **1.73** >7 days late |
| Avg payment by instalments | R$ 112 (1×) → R$ 415 (10×) |
| RFM champions | 15,792 customers, avg spend R$ 309.95 |

Full discussion in [`Reports/Ecommerce_SQL_Insights.md`](Reports/Ecommerce_SQL_Insights.md).

## 🔑 Key Findings

1. The marketplace grows fast through 2017–2018 (monthly revenue rises from R$ 120k in 2017-01 to ~R$ 950k in 2018).
2. **Retention is the weak point**: only 3.1% of customers ever purchase again.
3. Revenue is spread across many categories (top category = 9.3%), unlike a typical Pareto shape.
4. November 2017 is the single peak (Black Friday).
5. Late delivery is associated with much longer delivery times (31.5 vs 10.9 days), and the review query quantifies the score link.

## 💼 Business Recommendations

1. Launch a retention programme: 96,096 one-time buyers is the biggest asset.
2. Prioritise marketing on Champions (avg spend R$ 310) and win-back on "At risk" (22,558 customers).
3. Keep category breadth (no single category exceeds ~9%).
4. Investigate delivery SLAs where lateness is concentrated.
5. Plan capacity around November peaks.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\02_SQL_Data_Analysis\06_E-Commerce_Sales_Analysis
# any Python 3.10+; no external packages needed
```

## ▶️ Execution

```powershell
# 1. download the source database (once)
Invoke-WebRequest -Uri "https://huggingface.co/datasets/SuhasGholkar/olist-db/resolve/main/olist.sqlite" -OutFile "Dataset\olist.sqlite"

# 2. build the project database
python Scripts\01_build_database.py

# 3. run all queries (or one file: python Scripts\02_run_queries.py 05)
python Scripts\02_run_queries.py
```

## 📋 Results

All 7 SQL files execute without errors against `Database/ecommerce.db`; key figures are reproduced in the insights report.

## ⚠️ Limitations

- Olist data covers 2016–2018; marketplace dynamics have changed since.
- No cost data, so profit cannot be computed (revenue only).
- `customer_id` is per-order; person-level analysis uses `customer_unique_id`.
- Edge months are partial.
- SQLite syntax is used; MySQL/PostgreSQL equivalents are noted where they differ.

## 🚀 Future Improvements

- Port the schema to PostgreSQL/MySQL with a docker-compose setup.
- Add dbt models on top of the database.
- Build a Power BI report over the views (Project 36).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
