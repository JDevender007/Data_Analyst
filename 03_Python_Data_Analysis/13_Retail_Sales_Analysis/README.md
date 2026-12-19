<div align="center">

# 🏬 Retail Sales Analysis

### A modular Python analytics project on 9,994 Superstore retail orders ($2.30M sales, $286K profit, 793 customers) — sales & profit trends, category and sub-category profitability, regional performance, discount impact and shipping profiles, with tested code and generated charts.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-7%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 13 of the 50-project portfolio (Python category). It analyses the classic Superstore retail extract - 9,994 order lines, 5,009 orders, 793 customers - and answers the questions a retail analyst actually gets asked: where is profit made and lost, does discounting pay, which region performs, and how is delivery behaving. The code is a tested package (`src/`) with an executed notebook and eight generated charts.

## 🎯 Business Problem

- The company sells $2.30M but keeps only 12.5% as profit - where does the rest go?
- Which categories, sub-categories and regions create or destroy profit?
- Is discounting helping volume at the cost of profit?
- How do customer segments and shipping modes split the business?

## 🎯 Objectives

- Build a reproducible Python pipeline for retail sales data.
- Measure profitability, not just sales.
- Identify loss-making areas precisely.
- Quantify the discount-margin relationship.
- Deliver tested code, charts and a summary report.

## ❓ Business Questions

1. What are the headline sales, profit and margin?
2. How do sales and profit trend monthly?
3. Which sub-categories lose money?
4. Which region is most/least profitable?
5. What does each discount band do to margin?
6. Who are the customers (segments), and how fast is shipping?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/Sample_Superstore.xlsx` |
| Kind | Classic public Superstore sample (retail orders) |
| Rows | 9,994 order lines · 5,009 orders |
| Columns | 21 (Order/Ship dates, Segment, Region, Category, Sub-Category, Product, Sales, Quantity, Discount, Profit …) |
| Period | 2016 → 2019 (order dates in the file) |
| Customers | 793 |
| Missing values | 0 |

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · pytest · Jupyter (nbformat/nbconvert).

## 📁 Folder Structure

```text
13_Retail_Sales_Analysis/
├── Dataset/raw/Sample_Superstore.xlsx (committed)
├── src/
│   ├── data_loader.py      # schema validation + derived ship_days / margin / year_month
│   ├── analysis.py         # trends, categories, sub-categories, regions, discounts, segments
│   └── visualization.py    # 8 Matplotlib/Seaborn charts
├── notebooks/retail_sales_analysis.ipynb   (executed)
├── outputs/
│   ├── charts/             # 8 PNGs
│   ├── processed_data/     # 8 tables
│   └── reports/analysis_summary.md
├── tests/test_analysis.py  # 7 tests
├── run_analysis.py
├── requirements.txt
└── README.md
```

---

## 🧹 Data Cleaning

The extract has 0 missing values. The loader validates the 12 required columns, parses both dates, derives `ship_days`, `year_month` and `margin`, and rejects any row set with a missing Order ID.

---

## 🔬 Analysis Methodology

1. `load_raw()` - validated DataFrame with derived fields.
2. Aggregations in `analysis.py`: monthly trend, category, sub-category, region, discount bands, top products, segments, ship modes.
3. 8 charts rendered with Matplotlib/Seaborn.
4. `run_analysis.py` writes processed tables and the summary report.
5. `pytest` verifies that aggregations preserve totals.

---

## 📈 Key Results (verified run output)

| Metric | Value |
|---|---:|
| Orders | 5,009 |
| Customers | 793 |
| Sales | $2,297,200.86 |
| Profit | $286,397.02 |
| **Margin** | **12.47%** |
| Avg discount | 15.6% |
| Loss-making lines | 1,871 (18.7%) |
| Avg ship days | 4.0 |

### Discount vs margin (the headline finding)
| Discount | Lines | Margin |
|---|---:|---:|
| 0% | 4,798 | **29.5%** |
| 1–20% | 3,803 | 11.9% |
| 21–40% | 460 | **−15.3%** |
| 41%+ | 933 | **−77.4%** |

### Regions
| Region | Orders | Sales | Profit | Margin |
|---|---:|---:|---:|---:|
| West | 1,611 | $725,458 | $108,418 | 14.9% |
| East | 1,401 | $678,781 | $91,523 | 13.5% |
| Central | 1,175 | $501,240 | $39,706 | **7.9%** |
| South | 822 | $391,722 | $46,749 | 11.9% |

### Worst sub-categories
Tables −$17,725 (margin −8.6%) · Bookcases −$3,473 · Supplies −$1,189

## 🔑 Key Findings

1. **Discounting destroys margin**: 29.5% margin with no discount falls to −77.4% at 41%+ discounts. 1,393 lines discounted above 20% lost money in aggregate.
2. **18.7% of all order lines are loss-making.**
3. **Tables and Bookcases** are structurally unprofitable sub-categories.
4. **Central region** is the weakest profitable region (7.9% vs 14.9% West).
5. Consumer segment is half of sales (50.6%); Home Office is 18.7%.
6. Average order-to-ship time is 4.0 days.

## 💼 Business Recommendations

1. Cap discounts at 20% unless a clearance decision is documented.
2. Re-price or de-list Tables/Bookcases (or investigate freight costs there).
3. Review Central region pricing and mix.
4. Protect the West region playbook (best margin).
5. Keep the loss-making-line share as a tracked KPI (< 10% target).

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\03_Python_Data_Analysis\13_Retail_Sales_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/retail_sales_analysis.ipynb"
```

## 📋 Results

7 tests pass; the notebook executes end-to-end; 8 charts and 8 processed tables are written deterministically.

## ⚠️ Limitations

- Superstore is a public sample dataset with invented product names; patterns are realistic but not a live retailer.
- Profit figures come from the dataset (no independent cost model).
- Discount bands are coarse (4 bands).

## 🚀 Future improvements

- Regression of profit on discount, controlling for category and region.
- Elasticity estimation per sub-category.
- Power BI companion (Project 22).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
