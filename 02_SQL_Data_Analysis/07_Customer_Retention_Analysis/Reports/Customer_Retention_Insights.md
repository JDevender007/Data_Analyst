# Customer Retention Insights

**Project:** 07_Customer_Retention_Analysis · **Data:** Olist, 96,096 people (99,441 orders, 2016–2018)
**Tools:** SQLite SQL (CTEs, window functions) · Python runner

---

## 1. Executive summary

The marketplace acquires customers but does not keep them: **3.12% ever repurchase** and **71.1%** of the base is churned under a 180-day rule. Returning customers usually act within 30 days (1,533 of 2,997), so the first month after purchase is the decisive retention window. Customer value is only moderately concentrated (top decile = 38.5%), which means broad lifecycle campaigns matter more than VIP-only programmes. Counter-intuitively, larger first orders repeat *less* (2.42% vs 3.26%), so first-order size is not a useful targeting signal.

## 2. Method

Build `retention.db` from the public Olist source → baseline → cohorts → churn → CLV → RFM → lifecycle view. All figures from `Scripts/02_run_queries.py` output.

## 3. Findings

### 3.1 Repeat purchasing
| Orders per person | Customers |
|---:|---:|
| 1 | 93,099 |
| 2 | 2,745 |
| 3 | 203 |
| 4+ | 49 |

- Repeat rate: **3.12%** (2,997 / 96,096).
- Time to second purchase: **0–30 d: 1,533 · 31–90 d: 526 · 91–180 d: 427 · 180+ d: 511**.

### 3.2 Churn
- Churned: **68,352 (71.13%)**.
- Recency bands: 181–365 d: 39,762 · 365+ d: 28,447 · 91–180 d: 18,325 · 31–90 d: 9,553 · 0–30 d: 9.
- Highest churn among states with 500+ customers: PA 77.3%, MA 77.3%, CE 75.7%, SC 74.3%, RS 74.2%.

### 3.3 CLV (historical)
- Average R$ 166.59, max R$ 13,664.08.
- Deciles: top 10% = **38.5%** of value; decile 2 = 15.3%; bottom decile = 1.9%.
- Cohort averages are stable (R$ 154–190 across 2017–2018 cohorts).

### 3.4 RFM
| Segment | Customers | Avg value |
|---|---:|---:|
| 555 (champions) | 3,683 | R$ 476.05 |
| 444 | 3,740 | R$ 167.80 |
| 222 | 4,089 | R$ 70.51 |
| 111 (lost) | 3,994 | R$ 39.72 |

### 3.5 First-order value vs return
| First order | Customers | Repeat % |
|---|---:|---:|
| R$ 0–100 | 45,283 | 3.26% |
| R$ 101–200 | 30,685 | 3.02% |
| R$ 201–500 | 15,317 | 3.17% |
| R$ 500+ | 4,135 | 2.42% |

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | 30-day post-purchase win-back | most returns happen within 30 days |
| 2 | Campaign to middle deciles | deciles 2–5 hold 42.5% of value |
| 3 | State-level service review | PA/MA churn 77.3% |
| 4 | RFM-driven lifecycle campaigns | champions 12× the lowest spend |
| 5 | Don't prioritise high-ticket first buyers | 2.42% vs 3.26% repeat |

## 5. Limitations

- 180-day churn rule is a choice; a shorter window raises churn.
- Historical snapshot; no marketing touch data.
- Historical CLV, not a predictive model.
- Recency band 0–30 d has 9 customers because the dataset tail is sparse.

## 6. Reproducibility

```powershell
python Scripts\01_build_database.py
python Scripts\02_run_queries.py
```
