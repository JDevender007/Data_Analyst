# Customer Purchase Analysis — Business Insights Report

**Project:** 02_Customer_Purchase_Analysis
**Dataset:** `shopping_trends.csv` — 3,900 purchases × 18 attributes
**Total purchase value:** $233,081
**Tools:** Excel (tables, PivotTables, PivotCharts, slicers, dashboard) · SQL / DuckDB (validation)

---

## 1. Executive Summary

The customer base is overwhelmingly male (68% of purchases), Clothing dominates the product mix (44.7% of revenue), and the average basket is **$59.76** across the whole dataset. The most striking result is what does **not** move the basket: discounts, subscriptions, payment method, season and age group all leave the average purchase essentially flat (≈ $57–$62). Revenue differences between segments therefore come from **how many customers** each segment has, not from different spending behaviour.

Three findings deserve management attention:

1. **Discounts are not lifting basket size** ($59.28 with vs $60.13 without) even though 43% of purchases used one.
2. **Revenue is spread thinly across 25 products** — 20 items are needed to reach 80% of revenue.
3. **The female segment is a structural gap** (32% of purchases) rather than a low-value one: female baskets average *slightly more* ($60.25).

---

## 2. Scope and Methodology

- **Data quality gate first** (`SQL/05_data_quality.sql`): 3,900 rows, 0 duplicate customer IDs, 0 duplicate records, 0 missing keys. Ranges are plausible: Age 18–70, Purchase Amount $20–$100, Rating 2.5–5.0.
- **KPIs** computed identically in Excel and SQL; all six headline KPIs reconcile exactly (see README table).
- **Segmentation** by gender, age group, subscription status, purchase frequency, payment, season and state.
- **Concentration check** with a cumulative revenue share over items.

---

## 3. Findings

### 3.1 Revenue and product mix

| Category | Purchases | Revenue | Share | Avg basket |
|---|---:|---:|---:|---:|
| Clothing | 1,737 | $104,264 | 44.7% | $60.03 |
| Accessories | 1,240 | $74,200 | 31.8% | $59.84 |
| Footwear | 599 | $36,093 | 15.5% | $60.26 |
| Outerwear | 324 | $18,524 | 7.9% | $57.17 |

- Clothing is the revenue engine; Outerwear contributes under 8% with the **lowest** average basket ($57.17).
- Top items: Blouse $10,410 · Shirt $10,332 · Dress $10,320 · Pants $10,090 · Jewelry $10,010. Bottom: Jeans $7,548.
- **No Pareto concentration:** 20 of 25 items are needed to cover 80% of revenue. There is no "hero product" to over-invest in.

### 3.2 Customer segments

| Segment | Customers | Revenue | Avg basket |
|---|---:|---:|---:|
| Male | 2,652 | $157,890 | $59.54 |
| Female | 1,248 | $75,191 | $60.25 |

| Age group | Customers | Revenue | Avg basket |
|---|---:|---:|---:|
| 56+ | 1,105 | $65,256 | $59.06 |
| 46-55 | 753 | $45,619 | $60.58 |
| 26-35 | 742 | $44,342 | $59.76 |
| 36-45 | 729 | $43,234 | $59.31 |
| 18-25 | 571 | $34,630 | $60.65 |

- The 56+ group is the largest revenue segment (28%); the youngest group is smallest.
- Average baskets differ by less than $1.60 across all age groups and genders.
- **Subscription:** 1,053 subscribers (27.0%) generate $62,645 at $59.49 average vs $59.87 for non-subscribers. Subscription is a retention signal, not a spending signal.

### 3.3 Purchase behaviour

| Discount | Purchases | Revenue | Avg basket |
|---|---:|---:|---:|
| No | 2,223 | $133,670 | $60.13 |
| Yes | 1,677 | $99,411 | $59.28 |

| Season | Purchases | Revenue | Avg basket |
|---|---:|---:|---:|
| Fall | 975 | $60,018 | $61.56 |
| Spring | 999 | $58,679 | $58.74 |
| Winter | 971 | $58,607 | $60.36 |
| Summer | 955 | $55,777 | $58.41 |

- **Discount effect ≈ 0** (−$0.85 average), and it applies to 43% of all purchases. This is the clearest efficiency question in the dataset.
- Seasonality is weak: the Fall–Summer revenue spread is under 8% and average baskets span only $58.41–$61.56.
- Payment methods are used almost evenly (612–677 purchases each): no channel to deprioritise.
- Frequency is flat as well: "Every 3 Months" shoppers ($35,088) are only ~10% ahead of "Weekly" ($31,786).

### 3.4 Geography

- Montana leads ($5,784, 96 purchases); Alaska is lowest among the top-15 view ($4,867, 72). All 50 states sit in a narrow $3.4k–$5.8k band, so no state is a standout market.

---

## 4. Insights → Actions

| # | Insight | Evidence | Recommended action |
|---|---|---|---|
| 1 | Clothing drives 45% of revenue | $104,264 / 233,081 | Protect assortment, stock depth and merchandising for Clothing |
| 2 | Outerwear is the smallest and weakest category | $18,524, lowest avg basket $57.17 | Rationalise SKUs; keep only high-turn items |
| 3 | Discounts do not increase basket size | $59.28 vs $60.13 | Stop blanket discounts; run targeted A/B promo tests |
| 4 | Female customers are 32% of purchases but spend slightly more per basket | $60.25 vs $59.54 | Investigate acquisition and assortment for the female segment |
| 5 | Subscription correlates with retention, not spend | $59.49 vs $59.87 | Track subscription rate as a retention KPI (27.0% baseline) |
| 6 | Revenue is not concentrated | 20/25 items reach 80% | Avoid over-investing in a single "hero" product |
| 7 | Seasonality is weak | Fall $60,018 vs Summer $55,777 | Keep seasonal stock balanced; don't over-commit to one season |
| 8 | Payment mix is even | 612–677 per method | Maintain all six methods; no consolidation |

---

## 5. Limitations

- The dataset has no dates, so no time-series, trend or cohort analysis is possible here.
- Purchase amounts are nearly uniform between $20 and $100 (mean $59.76, std $23.69), which is typical of a **synthetic or heavily anonymised** public dataset. Segment differences should be read as a methodology demonstration, not as market truth.
- All associations are descriptive: no experiment was run, so "discounts don't lift baskets" is a correlation to be tested, not a causal proof.
- `Customer ID` is unique per row, so "customers" equals "purchases" in this data.

---

## 6. Reproducibility

All numbers in this report come from `SQL/*.sql` executed by `Scripts/run_sql_checks.py`:

```powershell
cd 02_Customer_Purchase_Analysis
python Scripts\run_sql_checks.py
```
