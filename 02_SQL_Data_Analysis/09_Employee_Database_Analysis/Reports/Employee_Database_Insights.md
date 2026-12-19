# Employee Database Insights

**Project:** 09_Employee_Database_Analysis · **Data:** synthetic HR database (200 employees, seed 42)
**Tools:** SQLite SQL (joins, CTEs, recursive CTE, window functions) · Python generator

---

## 1. Executive summary

The HR database is referentially clean and shows a mature workforce (45% with 10+ years of tenure) with a wide salary spread by level (Analyst avg ₹1.01M → Director avg ₹4.19M). Two things deserve HR attention: **senior salaries drifting above their job bands** (up to ₹6.52M vs a ₹3.2M band ceiling) and **unequal promotion rates** across departments (Analytics 36.4% vs Support 8.3%). Promotions raise pay by only 5.1% on average, and absence is fairly uniform (1.18–1.36 days/month).

## 2. Method

Generate reproducible synthetic data → load with schema constraints → integrity checks → headcount/demographics → salary (latest per employee via ROW_NUMBER, NTILE quartiles, band compliance) → hierarchy (self-join + recursive CTE) → promotions and attendance.

## 3. Findings

### 3.1 Integrity
All five FK checks return 0 orphans.

### 3.2 Headcount & demographics
| Department | Employees |
|---|---:|
| Marketing | 30 |
| Sales | 28 |
| Finance | 25 |
| Engineering / Operations / Support | 24 each |
| HR | 23 |
| Analytics | 22 |

- Gender: 53.5% M / 46.5% F.
- Tenure: 10+ years 90 · 5–10 years 61 · 2–5 years 34 · < 2 years 15.

### 3.3 Salary
| Level | Employees | Avg salary |
|---|---:|---:|
| Analyst | 38 | ₹1,010,675 |
| Senior Analyst | 34 | ₹1,376,233 |
| Manager | 45 | ₹2,040,949 |
| Senior Manager | 48 | ₹2,986,089 |
| Director | 35 | ₹4,191,642 |

- Payroll: Finance ₹65.6M, Marketing ₹64.0M, Sales ₹63.8M.
- Quartiles: Q1 ₹0.55–1.28M · Q4 ₹3.15–6.52M.
- **Band compliance**: many Director salaries exceed the band maximum - yearly increases compounded past the band.

### 3.4 Hierarchy
- 20 employees at the top (no manager), the rest report into the tree.
- Largest span of control: 6 direct reports (manager 30, HR).
- Recursive CTE walks any employee's chain to the top.

### 3.5 Promotions
| Department | Promotion % |
|---|---:|
| Analytics | 36.4 |
| Marketing | 33.3 |
| Operations | 25.0 |
| Finance | 24.0 |
| HR | 21.7 |
| Sales | 21.4 |
| Engineering | 16.7 |
| Support | 8.3 |

- Average 1,189 days from hire to first promotion.
- Average salary change at promotion: +5.1% (₹1.72M → ₹1.81M).

### 3.6 Attendance (2024)
Finance 1.36 avg days/month, Support 1.35, ... HR 1.18. The monthly trend fluctuates 0.98 (2023-03) to 1.69 (2023-05) but stays low overall.

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Re-calibrate salary bands | Directors up to ₹6.52M vs ₹3.2M band |
| 2 | Investigate Support's promotion rate | 8.3% vs 36.4% Analytics |
| 3 | Review promotion increments | only +5.1% |
| 4 | Continuous absence monitoring | monthly 0.98–1.69 days |
| 5 | Succession planning with the hierarchy queries | max span 6 |

## 5. Limitations

- Synthetic data (documented): patterns are plausible, not a real company.
- SQLite dialect; date functions differ on other engines (documented).
- Salary bands and increments were generator assumptions - findings test the *generated* system, though the SQL techniques are production-grade.

## 6. Reproducibility

```powershell
python Scripts\01_generate_and_build.py
python Scripts\02_run_queries.py
```
