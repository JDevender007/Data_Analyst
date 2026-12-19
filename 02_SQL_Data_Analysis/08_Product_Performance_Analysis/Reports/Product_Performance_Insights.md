# Product Performance Insights

**Project:** 08_Product_Performance_Analysis · **Data:** Olist catalogue (32,951 products, 112,650 items)
**Tools:** SQLite SQL (CTEs, window functions) · Python runner

---

## 1. Executive summary

The catalogue is **flat, not Pareto-shaped**: it takes 8,536 products (26%) to reach 80% of revenue, and all 72 categories to reach the same mark. Value is driven by **price band**: products over R$ 200 are 16% of the catalogue but 45% of revenue (R$ 6.08M). health_beauty leads by revenue (R$ 1.26M), while computers earns by far the most per product (R$ 7,432 from 30 SKUs). Half-over-half comparison shows declines are individual one-off items, not category-wide decay.

## 2. Method

Build `products.db` → catalogue profile → product revenue + Pareto → category ranking → H2 2017 vs H1 2018 comparison → views. All numbers from `Scripts/02_run_queries.py`.

## 3. Findings

### 3.1 Catalogue
- 32,951 products, 71 categories (+623 uncategorised).
- 100% of products in the catalogue sold at least once; 0 orphan items.
- Prices: min R$ 0.85, avg R$ 120.65, max R$ 6,735.

### 3.2 Concentration
| Items for revenue share | Products |
|---|---:|
| 80% | 8,536 |
| 95% | 19,837 |

Compare with a classic Pareto (8k of 33k is 26%, not the classic 20% - and no single category dominates).

### 3.3 Price bands
| Avg price band | Products | Units | Revenue |
|---|---:|---:|---:|
| < 50 | 11,201 | 37,670 | R$ 1,158,367 |
| 50–100 | 8,644 | 33,244 | R$ 2,425,170 |
| 100–200 | 7,662 | 27,916 | R$ 3,925,225 |
| 200+ | 5,444 | 13,820 | R$ 6,082,881 |

Cheap products sell 2.7× more units but earn 5× less.

### 3.4 Categories
| Rank | Category | Revenue | Share |
|---:|---|---:|---:|
| 1 | health_beauty | R$ 1,258,681 | 9.26% |
| 2 | watches_gifts | R$ 1,205,006 | 8.87% |
| 3 | bed_bath_table | R$ 1,036,989 | 7.63% |

Revenue per product: computers R$ 7,432 → health_beauty R$ 515 → ...

### 3.5 Growth and decline (H2 2017 → H1 2018, 20+ units)
| Product | Category | H2 2017 | H1 2018 | Change |
|---|---|---:|---:|---:|
| 3dd2a17… | computers_accessories | R$ 0 | R$ 38,384 | +R$ 38,384 |
| 25c3855… | baby | R$ 3,027 | R$ 35,880 | +R$ 32,853 |
| d6160fb… | computers | R$ 48,899 | R$ 0 | −R$ 48,899 |
| 588531f… | computers | R$ 28,292 | R$ 0 | −R$ 28,292 |

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Deepen the 200+ price band | 45% of revenue from 16% of products |
| 2 | Don't prune the long tail | 8,536 products for 80% |
| 3 | Grow computers assortment | R$ 7,432 revenue per product |
| 4 | Review top decliners individually | one-off products returning to zero |
| 5 | Fix 623 uncategorised products | catalogue hygiene |

## 5. Limitations

- Revenue-based only (no margin).
- Half-over-half is noisy for one-off products (threshold applied).
- 2016–2018 snapshot.

## 6. Reproducibility

```powershell
python Scripts\01_build_database.py
python Scripts\02_run_queries.py
```
