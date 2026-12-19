# Inventory Insights Report

**Project:** 03_Inventory_Analysis_Dashboard
**Data:** 5,036 store-product records (Johnygiya/Walmart_inventory_2024 sample) · Nov–Dec 2024
**Inventory value:** $652,394,185.46 · **Units in stock:** 2,586,975 · **Units sold:** 1,252,744
**Tools:** Python (pandas) · Excel (dashboard) · SQL (DuckDB validation)

---

## 1. Executive summary

$652.4M of inventory value sits across 5,036 records. Over a third of the records (1,737, 34.5%) are overstocked relative to sales, while 1,161 (23.0%) are understocked. Inventory value is Pareto-shaped: 320 of 500 products (64%) hold 80% of the value. The South region has the slowest turnover (average stock-to-sales ratio 9.10 vs 6.31 in the West) and the North holds the most value ($172.5M).

## 2. Method

1. Prepared the raw extract with documented exclusions (53 null and 11 negative stock records) and derived value, ratio, status, restock age, price band and ABC columns.
2. Built the Excel dashboard (9 shared-cache pivots, 9 charts, 3 slicers, 6 KPI cards).
3. Recomputed KPIs, ABC and regional summaries in SQL; every number matched.

## 3. Findings

### 3.1 Stock position
| Metric | Value |
|---|---:|
| Records | 5,036 |
| Inventory value | $652,394,185 |
| Units in stock | 2,586,975 |
| Units sold | 1,252,744 |
| Aggregate stock-to-sales | 2.07 |
| Average per-record ratio | 7.38 |

| Stock status | Records | Share |
|---|---:|---:|
| Healthy (ratio 1–3) | 2,138 | 42.4% |
| Overstock (> 3) | 1,737 | 34.5% |
| Understock (< 1) | 1,161 | 23.0% |

### 3.2 ABC by inventory value (products)
| Class | Products | Value | Share |
|---|---:|---:|---:|
| A | 320 | $521,584,485 | 80.0% |
| B | 110 | $97,989,242 | 15.0% |
| C | 70 | $32,820,459 | 5.0% |

### 3.3 Regions
| Region | Records | Inventory value | Units sold | Avg ratio |
|---|---:|---:|---:|---:|
| North | 1,294 | $172,496,067 | 321,994 | 6.50 |
| East | 1,265 | $164,387,451 | 311,074 | 7.59 |
| West | 1,212 | $158,701,567 | 306,018 | 6.31 |
| South | 1,265 | $156,809,100 | 313,658 | 9.10 |

### 3.4 Top products by inventory value
P00347 ($3.36M), P00098 ($3.34M), P00071 ($3.31M) … all top-10 products hold $2.6–3.4M each.

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Clear or rebalance overstock | 1,737 records (34.5%), $ value tied up |
| 2 | Replenish understock first | 1,161 records below ratio 1 |
| 3 | Prioritise A-class in cycle counts | 320 products = 80% of value |
| 4 | Review South turnover | avg ratio 9.10 vs 6.31 West |
| 5 | Fix data capture | negative stock, unusable store keys |

## 5. Limitations

- Price is used as the value proxy (no unit cost).
- Store identifiers are not usable; analysis is regional.
- Ratios are sensitive to low-sales records (hence both aggregate and per-record figures are reported).
- Sample data with synthetic-like patterns.

## 6. Reproducibility

```powershell
python Python\01_prepare_data.py
python Scripts\run_sql_checks.py
```
