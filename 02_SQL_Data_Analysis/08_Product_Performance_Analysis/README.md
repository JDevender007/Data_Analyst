<div align="center">

# 🏷️ Product Performance Analysis

### A SQL catalogue study on 32,951 Olist products and 112,650 items sold (R$ 13.59M) — revenue concentration, category rankings, price-vs-volume mix, and half-over-half growth/decline detection with window functions.

![SQL](https://img.shields.io/badge/SQL-SQLite-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 08 of the 50-project portfolio. It profiles the product catalogue of the Olist marketplace: which products and categories earn, how concentrated revenue is, whether cheap or expensive items drive volume, and which products are growing or declining between H2 2017 and H1 2018.

## 🎯 Business Problem

A catalogue of ~33k products needs pruning and ranking decisions:

- Which categories deserve merchandising investment?
- Is revenue concentrated in a few products (protect them) or spread thin (broad strategy)?
- Which products are silently dying?
- Where is revenue per product highest?

## 🎯 Objectives

- Build a product-focused database.
- Rank products and categories with window functions.
- Detect growth/decline with period comparisons.
- Package performance into reusable views.
- Document findings for merchandising decisions.

## ❓ Business Questions

1. How large is the catalogue, and does everything sell?
2. How many products make 80% of revenue?
3. Which categories lead, and which earn most per product?
4. Do expensive or cheap products drive volume?
5. Which products grew or declined significantly half over half?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Dataset | Olist Brazilian e-commerce public dataset |
| Source (used) | Hugging Face: `SuhasGholkar/olist-db` |
| URL | https://huggingface.co/datasets/SuhasGholkar/olist-db |
| Tables | products (32,951) · orders (99,441) · order_items (112,650) |
| Period | 2016-09 → 2018-10 |
| License | Public research dataset |

## 🛠 Technologies

SQLite · SQL (joins, subqueries, CTEs, window functions ROW_NUMBER/RANK/running sums) · Python (`sqlite3`) runner.

## 📁 Folder Structure

```text
08_Product_Performance_Analysis/
├── Dataset/          # olist.sqlite source (gitignored)
├── Database/         # schema.sql + products.db (generated, gitignored)
├── SQL/
│   ├── 01_catalogue_overview.sql
│   ├── 02_product_revenue.sql
│   ├── 03_category_performance.sql
│   ├── 04_trends.sql
│   └── 05_views_and_ranking.sql
├── Scripts/          # 01_build_database.py, 02_run_queries.py
├── Documentation/    # data_dictionary.md
├── Reports/          # Product_Performance_Insights.md
└── README.md
```

---

## 🔬 Methodology

1. Load products/orders/items into `products.db` (PK/FK, indexes).
2. Profile the catalogue (breadth, sold vs unsold, price stats).
3. Rank products by revenue and measure Pareto concentration.
4. Rank categories with `RANK()` and cumulative share.
5. Compare H2 2017 vs H1 2018 per product for growth/decline.
6. Expose `vw_product_performance` and `vw_category_performance`.

---

## 📈 Key Results (verified query output)

| Metric | Value |
|---|---|
| Products / categories | 32,951 / 71 (623 uncategorized) |
| Products that ever sold | 32,951 (100%) |
| Item revenue | R$ 13,591,643.70 (avg price R$ 120.65, max R$ 6,735) |
| Products for 80% of revenue | **8,536** (26% of catalogue) |
| Products for 95% of revenue | 19,837 |
| Top category | health_beauty R$ 1,258,681 (9.26%) |
| Highest revenue per product | computers R$ 7,432 (30 products) |
| Price band revenue | <50: R$ 1.16M · 50–100: R$ 2.43M · 100–200: R$ 3.93M · 200+: R$ 6.08M |
| Biggest grower (H1 2018 vs H2 2017) | 3dd2a17… +R$ 38,384 |
| Biggest decliner | d6160fb… −R$ 48,899 |

## 🔑 Key Findings

1. **Revenue is not concentrated**: 8,536 products are needed for 80% - a long-tail catalogue, so a broad assortment strategy beats a "hero product" strategy.
2. **Higher price bands earn more**: the 200+ band (5,444 products) generates R$ 6.08M - 45% of revenue from 16% of products.
3. **health_beauty leads categories** (9.26%), but **computers earns 10× more per product** (R$ 7,432) with only 30 SKUs.
4. **All 72 categories are needed for 80% of revenue** - no dominant category at all.
5. **Declines are product-level, not category-level**: top decliners are one-off high-value items returning to zero, which is why half-over-half comparison needs a volume threshold (20+ units used here).

## 💼 Business Recommendations

1. Focus assortment depth on the 200+ price band and computers, where revenue-per-product is highest.
2. Do not prune the long tail blindly: it takes 8.5k products to reach 80%.
3. Review products with sharp half-over-half decline individually (they're often seasonal one-offs).
4. Use the two views as the single source for merchandising reports.
5. Investigate the 623 uncategorised products (catalogue hygiene).

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\02_SQL_Data_Analysis\08_Product_Performance_Analysis
# Python 3.10+ standard library only
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/datasets/SuhasGholkar/olist-db/resolve/main/olist.sqlite" -OutFile "Dataset\olist.sqlite"
python Scripts\01_build_database.py
python Scripts\02_run_queries.py
```

## 📋 Results

All 5 SQL files run without errors; numbers above come from their output.

## ⚠️ Limitations

- Revenue only (no cost) - "performance" means revenue units, not profit.
- Olist catalogue is 2016–2018.
- Half-over-half comparison is sensitive to one-off orders; a volume threshold mitigates but does not remove this.
- 623 products lack a category.

## 🚀 Future Improvements

- Add margin data for true product profitability.
- Rank by a composite score (revenue + growth + margin).
- Power BI report over the views (Project 38).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
