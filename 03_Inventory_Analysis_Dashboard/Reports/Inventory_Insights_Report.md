# Inventory Insights Report

**Project:** 03_Inventory_Analysis_Dashboard
**Data:** UCI Online Retail II — 1,003,486 clean demand lines, Dec 2009 – Dec 2011, UK online giftware retailer
**Revenue analysed:** £19,675,940.59 · **SKUs:** 4,737 · **Invoices:** 39,568

---

## 1. Executive Summary

The catalogue follows a textbook Pareto shape: **1,030 A-class SKUs (21.7%) produce 80.0% of revenue**, while 2,443 C-class SKUs produce 5.0%. The real risk is not the tail, it is the middle: **536 A-class SKUs have erratic demand (AZ segment) and carry £6.05M (30.8%) of revenue**. These are high-value products whose demand swings month to month, so they need either more safety stock or shorter supplier lead times. Meanwhile **1,365 SKUs (28.8%) are dead** and represent £1.42M (7.2%) of historical revenue with no sales in the final 180 days.

Demand is strongly seasonal: revenue peaks in October–November (£1.45M in Nov 2011) and bottoms in February (£0.51M), a ~2.8× swing that should drive the buying calendar.

---

## 2. Method

1. **Cleaning** (`Python/01_clean_transactions.py`): 1,067,371 raw lines → 1,003,486 demand lines after removing duplicates (34,335), cancellations/returns (19,104), rows missing product identity (4,275), non-product codes (4,444) and non-positive quantity/price (1,727).
2. **Inventory master** (`Python/02_build_inventory_master.py`): per SKU demand statistics from a 25-month matrix (zeros included), ABC on revenue, XYZ on coefficient of variation, safety stock, reorder point and EOQ.
3. **Independent validation** (`SQL/*.sql` via `Scripts/run_sql_checks.py`): revenue, units, SKUs, ABC counts and dead stock recomputed with SQL window functions and reconciled exactly.

**Assumptions (documented in the code):** lead time 30 days · 95% service level (z = 1.65) · 20% annual holding rate · £50 order cost · σ_daily = σ_monthly / √30.

---

## 3. Findings

### 3.1 ABC classification (revenue concentration)

| Class | SKUs | Share of SKUs | Revenue | Share |
|---|---:|---:|---:|---:|
| A | 1,030 | 21.7% | £15,738,137 | 80.0% |
| B | 1,264 | 26.7% | £2,953,075 | 15.0% |
| C | 2,443 | 51.6% | £984,729 | 5.0% |

### 3.2 XYZ classification (demand variability)

| Class | SKUs | Meaning | Policy |
|---|---:|---|---|
| X | 98 | stable demand | automatic replenishment |
| Y | 746 | moderate fluctuation | periodic review |
| Z | 3,893 | erratic / intermittent | manual review, min-max |

### 3.3 The ABC-XYZ matrix (where the risk is)

| Segment | SKUs | Revenue |
|---|---:|---:|
| AY | 407 | £7,240,926 |
| AZ | 536 | £6,054,029 |
| AX | 87 | £2,443,181 |
| BZ | 1,040 | £2,390,614 |
| CZ | 2,317 | £905,139 |
| BY | 214 | £532,062 |
| CY | 125 | £78,714 |
| BX | 10 | £30,399 |
| CX | 1 | £876 |

Only 87 A-class SKUs are stable (AX). The **AZ block is the operational hotspot**: 536 SKUs, 31% of revenue, volatile month-to-month.

### 3.4 Dead stock

- 1,365 SKUs with no sale in the last 180 days (28.8% of the catalogue)
- £1,416,621 of historical revenue, now zero
- These occupy warehouse space and working capital

### 3.5 Seasonality

Monthly revenue ranges from £507,867 (Feb 2011) to £1,452,116 (Nov 2011). October and November dominate in both years (giftware pre-Christmas), with a sharp Q1 trough.

---

## 4. Recommendations

| # | Recommendation | Evidence | Expected impact |
|---|---|---|---|
| 1 | Focus forecasting and buying time on the 1,030 A-SKUs | 80% of revenue | highest leverage per planner hour |
| 2 | Re-plan AZ SKUs first: raise safety stock or cut lead time | 536 SKUs = 30.8% of revenue | fewer stockouts on the bestsellers |
| 3 | Clear or discount the 1,365 dead SKUs | 28.8% of catalogue, no sales in 180 days | freed warehouse space and cash |
| 4 | Long-tail policy for C class (min-stock, order-on-demand) | 2,443 SKUs = 5% of revenue | lower replenishment overhead |
| 5 | Build stock ahead of Oct–Nov, wind down in Q1 | 2.8× seasonal swing | fewer lost sales in peak |

---

## 5. Limitations

- The dataset has no stock-on-hand, unit cost or supplier lead time, so reorder points, safety stock and EOQ are **demand-driven estimates** under documented assumptions, not a full MRP.
- Returns/cancellations were excluded from demand (19,104 lines) and are not netted per SKU.
- 226,845 lines (22.6%) are guest orders with no customer ID; product analysis includes them, customer analysis cannot.
- XYZ uses monthly buckets over 25 months; very intermittent SKUs are Z by construction.
- In the Excel dashboard, currency digits follow the machine locale (Indian grouping is a rendering convention; values are correct).

---

## 6. Reproducibility

```powershell
python Python\01_clean_transactions.py   # cleaned_transactions.csv
python Python\02_build_inventory_master.py  # inventory_master.csv + summaries
python Scripts\run_sql_checks.py         # independent SQL validation
```
