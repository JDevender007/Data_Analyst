# Customer Purchase Insights Report

**Project:** 02_Customer_Purchase_Analysis · **Data:** 3,900 purchases · **Total:** $233,081 · **Avg:** $59.76
**Tools:** Excel (dashboard) · SQL/DuckDB (validation)

---

## 1. Executive summary

The base is male-dominated (68% of purchases), revenue is led by Clothing (44.7%), and the average basket is essentially identical across every segment (~$59–61). Discounts (43% of purchases) neither raise the basket ($59.28 vs $60.13) nor the rating (3.74 vs 3.76), and subscriptions (27%) don't change spend either ($59.49 vs $59.87). Segment revenue differences are therefore driven by segment size, not by spending behaviour.

## 2. Method

1. Validated the raw file (0 missing, 0 duplicates), derived `Age Group`, saved cleaned data.
2. Excel: Raw_Data / Cleaned_Data tables, 9 PivotTables on one shared cache, 9 pivot charts, 3 slicers, 6 KPI cards.
3. SQL (DuckDB): recomputed all KPIs, segments, category shares and discount effects.

## 3. Findings

### 3.1 Segments
| Segment | Purchases | Value | Avg |
|---|---:|---:|---:|
| Male | 2,652 | $157,890 | $59.54 |
| Female | 1,248 | $75,191 | $60.25 |
| 56+ | 1,105 | $65,256 | — |
| 46-55 | 753 | $45,619 | — |
| Subscribed | 1,053 | $62,645 | $59.49 |
| Not subscribed | 2,847 | $170,436 | $59.87 |

### 3.2 Category mix
| Category | Purchases | Value | Share |
|---|---:|---:|---:|
| Clothing | 1,737 | $104,264 | 44.7% |
| Accessories | 1,240 | $74,200 | 31.8% |
| Footwear | 599 | $36,093 | 15.5% |
| Outerwear | 324 | $18,524 | 7.9% |

### 3.3 Discounts
| Discount | Purchases | Avg basket | Avg rating |
|---|---:|---:|---:|
| Yes | 1,677 | $59.28 | 3.74 |
| No | 2,223 | $60.13 | 3.76 |

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Keep Clothing stocked and merchandised | 44.7% of revenue |
| 2 | Rationalise Outerwear | 7.9% of revenue |
| 3 | Replace blanket discounts with tested targeting | no lift in basket or rating |
| 4 | Grow the female segment | 32% of purchases but slightly higher basket |
| 5 | Track subscription for retention, not spend | no basket difference |

## 5. Limitations

- No dates → no trend analysis.
- Amounts look synthetic (near-uniform $20–100).
- One purchase per Customer ID.
- Associations only, no causal claims.

## 6. Reproducibility

```powershell
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```
