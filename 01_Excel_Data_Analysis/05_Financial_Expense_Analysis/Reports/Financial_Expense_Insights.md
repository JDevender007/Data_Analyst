# Financial Expense Insights Report

**Project:** 05_Financial_Expense_Analysis
**Data:** 331,456 public expense records, Brazilian Chamber of Deputies, 2023–2024
**Total:** R$ 396,230,490.18 · **Average:** R$ 1,195.42 · **Tools:** Python · Excel · SQL

---

## 1. Executive summary

Parliamentary expenses total **R$ 396.2M over 24 months**. The budget is dominated by **Publicity (41.6%)** and **Vehicle rental (17.9%)**; air travel and office support add another 27.6% together. Spending is remarkably stable month to month (R$ 14–22M) with December peaks in both years. Party totals follow party size (PL R$ 67.1M, PT R$ 56.1M), and individual deputy totals are tightly clustered (R$ 1.13–1.19M in the top 10), consistent with a quota system rather than outlier behaviour.

## 2. Method

1. Cleaned 369,928 raw rows (38,472 exact duplicates removed) → 331,456 records.
2. Mapped 19 official expense types to 11 English categories with documented keyword rules.
3. Built the Excel dashboard (8 shared-cache pivots, 9 charts, 3 slicers, 6 KPI cards).
4. Recomputed all KPIs and rankings in SQL (DuckDB); every figure matched.

## 3. Findings

### 3.1 Category mix
| Category | Records | Amount (R$) | Share |
|---|---:|---:|---:|
| Publicity | 26,952 | 164,961,004 | 41.6% |
| Vehicle rental | 12,157 | 70,759,951 | 17.9% |
| Air travel | 73,953 | 54,757,297 | 13.8% |
| Office support | 34,812 | 54,623,304 | 13.8% |
| Fuel | 116,573 | 35,985,727 | 9.1% |
| Taxi / Tolls / Parking | 35,750 | 6,319,393 | 1.6% |
| Telecom | 13,303 | 4,547,292 | 1.1% |
| Security | 795 | 2,704,665 | 0.7% |
| Food | 15,655 | 1,095,348 | 0.3% |
| Other | 496 | 306,721 | 0.1% |
| Ground travel | 1,010 | 169,786 | 0.0% |

### 3.2 Monthly pattern
- Peak: **2024-12 R$ 22.4M** and 2023-12 R$ 22.4M.
- Trough: 2023-01 R$ 1.9M (partial month, 710 records only).
- Typical month: R$ 15–19M.

### 3.3 Concentration
| Dimension | Leader | Amount |
|---|---|---:|
| Deputy | Zé Haroldo Cathedral | R$ 1,189,898 |
| Party | PL | R$ 67,109,610 |
| State | SP | R$ 47,334,262 |
| Supplier | TAM (airline) | R$ 27,040,605 |

Top-10 deputies are within R$ 1.13–1.19M of each other: the per-deputy expense quota caps variation, so this is a ceiling effect, not evidence of misconduct. The three largest suppliers are the major Brazilian airlines (TAM R$ 27.0M, GOL R$ 12.9M, AZUL R$ 10.5M), so air travel is effectively an oligopoly purchase.

### 3.4 Outliers and adjustments
- Largest single expense: **R$ 209,948**.
- 14,110 negative rows (refunds/adjustments), most negative −R$ 6,683.44; they net out in totals.

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Audit Publicity first | 41.6% of spend |
| 2 | Review vehicle-rental contracts | 17.9% |
| 3 | Screen top suppliers | supplier concentration |
| 4 | Track refunds | 14,110 negative rows |
| 5 | Plan for December peaks | R$ 22.4M in Dec both years |

## 5. Limitations

- Expenses only; no budget baseline in the source.
- Keyword category mapping, documented in code.
- Public disclosure data may contain artefacts; no claims about individuals.
- 2023-01 is partial.

## 6. Reproducibility

```powershell
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```
