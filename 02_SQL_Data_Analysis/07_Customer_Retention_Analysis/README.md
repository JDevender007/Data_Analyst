<div align="center">

# 🔁 Customer Retention Analysis

### A SQL customer-lifecycle study on 96,096 Olist marketplace customers — repeat purchasing, cohort retention, churn, CLV concentration and RFM segmentation, built on a normalized SQLite database.

![SQL](https://img.shields.io/badge/SQL-SQLite-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 07 of the 50-project portfolio. It answers one question deeply: **do customers come back?** Using the Olist e-commerce database (customers, orders, items, payments), it measures repeat rates, builds cohort retention, defines and measures churn, analyses CLV concentration and segments customers with RFM.

## 🎯 Business Problem

For a marketplace, acquisition without retention is a leaking bucket. Management needs to know:

- What share of customers ever repurchase, and how fast do they return?
- Which acquisition cohorts retain better?
- How much revenue is churned, and how concentrated is CLV?
- Does a bigger first order predict a return?

## 🎯 Objectives

- Build a focused retention database with documented schema.
- Quantify repeat purchasing, cohorts, churn, CLV and RFM in SQL.
- Package the customer lifecycle into a reusable view.
- Document findings and retention recommendations.

## ❓ Business Questions

1. What is the repeat-purchase rate, and how many orders does a typical customer place?
2. After how many days do returning customers come back?
3. How does retention decay by months since first purchase?
4. What is the churn rate under a documented definition, and does it vary by state?
5. How concentrated is customer value?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Dataset | Olist Brazilian e-commerce public dataset |
| Source (used) | Hugging Face: `SuhasGholkar/olist-db` |
| URL | https://huggingface.co/datasets/SuhasGholkar/olist-db |
| Tables | customers (99,441) · orders (99,441) · order_items (112,650) · payments (103,886) |
| Period | 2016-09 → 2018-10 |
| License | Public research dataset |

Customer identity: `customer_id` is per order; the **person** is `customer_unique_id` (96,096 unique people). Every customer metric uses the person key.

---

## 🛠 Technologies

SQLite · SQL (joins, CTEs, window functions: ROW_NUMBER, NTILE, running aggregates) · Python (`sqlite3`) for building and running the query library. SQL is portable to MySQL/PostgreSQL (see the data dictionary).

## 📁 Folder Structure

```text
07_Customer_Retention_Analysis/
├── Dataset/          # olist.sqlite source (gitignored)
├── Database/         # schema.sql + retention.db (generated, gitignored)
├── SQL/
│   ├── 01_baseline.sql
│   ├── 02_cohort_retention.sql
│   ├── 03_churn_analysis.sql
│   ├── 04_clv_analysis.sql
│   ├── 05_advanced_rfm.sql
│   └── 06_views.sql
├── Scripts/          # 01_build_database.py, 02_run_queries.py
├── Documentation/    # data_dictionary.md
├── Reports/          # Customer_Retention_Insights.md
└── README.md
```

---

## 🔬 Methodology

1. Build `retention.db` from the public source with PK/FK constraints and indexes.
2. Measure the baseline: orders per person, repeat rate, time-to-second-purchase.
3. Build cohort retention by first-purchase month.
4. Define churn (no order in the final 180 days), measure it overall and by state.
5. Measure CLV concentration (deciles) and cohort CLV.
6. Segment with RFM (NTILE 5) and test whether first-order size predicts return.
7. Wrap the lifecycle in `vw_customer_lifecycle`.

---

## 📈 Key Results (verified query output)

| Metric | Value |
|---|---|
| Unique customers | 96,096 |
| Repeat customers | 2,997 (3.12%) |
| Fastest returners | 1,533 within 30 days |
| Churn (180-day rule) | 68,352 customers (71.13%) |
| Avg historical CLV | R$ 166.59 (max R$ 13,664.08) |
| Top-decile share of value | 38.5% |
| Highest-churn states | PA / MA (77.3%) |
| RFM champions (555) | 3,683 customers, avg R$ 476.05 |
| Repeat % by first-order size | 3.26% (0-100) → 2.42% (500+) |

## 🔑 Key Findings

1. **Retention is the core weakness**: 96.9% of customers never order twice.
2. Those who do return mostly come back **within 30 days** (1,533 of 2,997).
3. **Value is only moderately concentrated**: the top 10% of customers hold 38.5% of revenue - retention efforts must target the mass, not just whales.
4. **Churn is high everywhere** (71.1% overall; 72.7–77.3% across big states).
5. **Bigger first orders do not repeat more** (2.42% for R$ 500+ vs 3.26% for R$ 0–100): first-order size is not a targeting signal.
6. RFM champions spend ~12× the lowest segments (R$ 476 vs ~R$ 40).

## 💼 Business Recommendations

1. Run a post-purchase win-back campaign in the first 30 days (the natural return window).
2. Target the middle deciles (2–5), where most unrecovered value sits.
3. Investigate state-level churn differences (PA, MA, CE) for fulfilment or service issues.
4. Use RFM segments for lifecycle campaigns: VIP for 555, reactivation for low-r low-f.
5. Do not prioritise high-ticket first buyers for retention; they repeat less.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\02_SQL_Data_Analysis\07_Customer_Retention_Analysis
# no external packages (Python 3.10+ stdlib only)
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/datasets/SuhasGholkar/olist-db/resolve/main/olist.sqlite" -OutFile "Dataset\olist.sqlite"
python Scripts\01_build_database.py
python Scripts\02_run_queries.py          # or: python Scripts\02_run_queries.py 03
```

## 📋 Results

All 6 SQL files run cleanly; headline numbers are in the table above and discussed in [`Reports/Customer_Retention_Insights.md`](Reports/Customer_Retention_Insights.md).

## ⚠️ Limitations

- Churn definition (180 days) is a choice; results under 90 days differ.
- The dataset is a marketplace snapshot (2016–2018), not a live CRM.
- CLV is historical monetary value, not a predictive model.
- Edge months are partial.

## 🚀 Future Improvements

- Probabilistic CLV (BG/NBD + Gamma-Gamma) in Python.
- Survival analysis of time-to-second-purchase.
- Port to PostgreSQL and expose the view to a BI tool.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
