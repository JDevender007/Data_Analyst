# Sales Performance Insights Report

**Project:** 01_Sales_Performance_Dashboard
**Data:** UCI Online Retail II — 1,003,486 clean sales lines, Dec 2009 – Dec 2011, UK online retailer
**Revenue:** £19,675,940.59 · **Invoices:** 39,568 · **Units:** 11,188,234 · **Countries:** 43

---

## 1. Executive Summary

The retailer's revenue is strongly seasonal (November peaks at ~£1.45M, February bottoms at ~£0.51M) and heavily concentrated in the United Kingdom (85.5% of revenue). Average order value is £497.27, but the distribution is dominated by outliers: the single largest invoice is £168,469.60 from one wholesale line. Product revenue is spread across thousands of SKUs, led by giftware such as the Regency Cakestand (£330,590).

## 2. Method

1. Cleaned 1,067,371 raw lines to 1,003,486 sales lines (duplicates, cancellations, non-products and invalid rows removed with documented rules).
2. Aggregated to invoice grain (39,568 rows) and verified that revenue and units reconcile exactly.
3. Built Excel PivotCharts on a shared cache with 3 connected slicers and 6 formula-driven KPI cards.
4. Recomputed KPIs, monthly sales, country and product rankings in SQL (DuckDB).

## 3. Findings

### 3.1 Seasonality (monthly revenue)

| Month | Revenue | Invoices |
|---|---:|---:|
| 2010-11 | £1,436,459 | 2,720 |
| 2011-11 | £1,452,116 | 2,751 |
| 2011-02 (trough) | £507,867 | 1,093 |

November is ~2.8× the February trough in both years.

### 3.2 Country concentration

| Country | Revenue | Share |
|---|---:|---:|
| United Kingdom | £16,830,812 | 85.5% |
| EIRE | £625,038 | 3.2% |
| Netherlands | £549,773 | 2.8% |
| Germany | £383,419 | 1.9% |
| France | £311,147 | 1.6% |

### 3.3 Products

| Product | Orders | Units | Revenue |
|---|---:|---:|---:|
| Regency Cakestand 3 Tier | 3,918 | 26,478 | £330,590 |
| White Hanging Heart T-Light Holder | 5,464 | 94,719 | £261,169 |
| Jumbo Bag Red Retrospot | 4,013 | 97,176 | £182,681 |
| Paper Craft, Little Birdie | 1 | 80,995 | £168,470 |

The fourth product entered the top list through a **single wholesale order** of 80,995 units — the same invoice that is the largest order in the dataset.

### 3.4 Order profile

- Average order: £497.27 · median far lower (outliers dominate)
- Largest order: £168,469.60 (invoice 581483)
- Average units per order: 282.8

## 4. Recommendations

| # | Recommendation | Evidence | Expected impact |
|---|---|---|---|
| 1 | Stock and staff for the Oct–Nov peak | 2.8× seasonal swing | fewer stockouts in peak |
| 2 | Grow EU markets | UK = 85.5% | diversification of revenue risk |
| 3 | Report B2B and B2C separately | one £168k wholesale invoice vs £497 average | honest averages, better targeting |
| 4 | Capture Customer ID at checkout | 22.6% guest lines | customer-level analytics becomes possible |
| 5 | Monitor bestseller continuity | top SKU = 3,918 orders | protect the revenue core |

## 5. Limitations

- No cost data: revenue only, no profit.
- Returns/cancellations excluded, not netted.
- The dataset covers one retailer (UK giftware) in 2009–2011.

## 6. Reproducibility

```powershell
python Python\01_clean_data.py
python Python\02_build_excel_data.py
python Scripts\run_sql_checks.py
```
