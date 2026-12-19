# E-Commerce SQL Insights Report

**Project:** 06_E-Commerce_Sales_Analysis
**Data:** Olist Brazilian e-commerce · 99,441 orders · 112,650 items · 2016-09 → 2018-10
**Engine:** SQLite (queries portable to MySQL/PostgreSQL) · **Runner:** `Scripts/02_run_queries.py`

---

## 1. Executive Summary

The marketplace scaled from near-zero to ~R$ 1M per month between 2017 and 2018, but **only 3.1% of customers ever repurchased**. Revenue is spread broadly across categories (leader at 9.3%), so the growth constraint is retention, not assortment. Operationally, freight costs **16.6% of item value**, and delivery lateness is strongly associated with review scores: **4.29 stars on time → 3.18 (1–7 days late) → 1.73 (> 7 days late)**.

## 2. Method

1. Built a normalized 6-table SQLite database (547,592 rows) from the public Olist source, with PK/FK constraints and 7 indexes (`Database/schema.sql`).
2. Wrote 7 SQL files covering exploration, customer, product and sales analysis, advanced analytics (RFM, cohorts, Pareto, ranking), reusable views and query-plan optimization.
3. Ran everything with `python Scripts/02_run_queries.py`; numbers below come from that output.

## 3. Findings

### 3.1 Data & volume
- 99,441 orders, 96,478 delivered (97.0%), 625 canceled, 609 unavailable.
- Period 2016-09 → 2018-10 (edge months are partial: 2016-09/12 and 2018-09 have 1–2 orders).

### 3.2 Customers
- **Repeat rate: 3.12%** (2,997 repeat buyers of 96,096 people).
- SP concentrates demand: 40,302 customers, 41,746 orders (then RJ 12,384, MG 11,259).
- RFM: Champions 15,792 (avg spend R$ 309.95); At-risk 22,558 (avg R$ 245.13); Hibernating 15,880.

### 3.3 Products
- Top category health_beauty: R$ 1,258,681 (9.26%), then watches_gifts R$ 1,205,006 (8.87%), bed_bath_table R$ 1,036,989 (7.63%).
- Top products are also health_beauty (R$ 63,885 from 195 units).
- Some products were never sold - see `03_product_analysis.sql` statement 4.

### 3.4 Sales & payments
- Monthly revenue grows from R$ 120k (2017-01) to ~R$ 950k (2018-01..05); **2017-11 = R$ 1,003,862** (Black Friday).
- Payment mix: credit card R$ 12.54M (76,795 payments), boleto R$ 2.87M, voucher R$ 379k, debit R$ 218k.
- **Instalments track basket size**: avg payment R$ 112 at 1× vs R$ 415 at 10×.
- Freight: R$ 2,251,910 vs R$ 13,591,644 item value = **16.6%**.

### 3.5 Delivery quality (the strongest signal)
| Delivery vs estimate | Orders | Avg review |
|---|---:|---:|
| On time / early | 88,658 | **4.29** |
| 1–7 days late | 4,428 | **3.18** |
| More than 7 days late | 3,273 | **1.73** |

Late orders also take far longer overall (31.5 vs 10.9 days on average).

### 3.6 Query optimization
`EXPLAIN QUERY PLAN` shows `state = 'SP'` using `idx_customers_state` (SEARCH) while `LOWER(state) = 'sp'` forces a SCAN; a raw timestamp range uses `idx_orders_purchase` while `strftime(...) = '2018-01'` scans. Rule: keep functions off indexed columns.

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Launch retention/CRM programme | 96,096 one-time buyers; 3.1% repeat rate |
| 2 | Win back "At risk" segment | 22,558 customers, avg spend R$ 245 |
| 3 | Fix delivery SLAs | review score falls 4.29 → 1.73 with lateness |
| 4 | Re-examine freight pricing | 16.6% of item value |
| 5 | Plan for November peaks | R$ 1.0M single month |

## 5. Limitations

- No cost data: revenue only.
- Olist data is 2016–2018.
- Correlations (lateness ↔ reviews) are not causal proof.
- Review table has orders without unique review ids.

## 6. Reproducibility

```powershell
python Scripts\01_build_database.py
python Scripts\02_run_queries.py
```
