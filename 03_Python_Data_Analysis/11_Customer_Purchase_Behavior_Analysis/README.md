<div align="center">

# 🧠 Customer Purchase Behavior Analysis

### A modular Python analytics project on 98,201 real Olist marketplace orders (94,985 customers) — RFM segmentation, lifetime-value concentration, repeat-purchase behaviour and category performance, with tested code, executed notebooks and generated charts.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20NumPy%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-7%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 11 of the 50-project portfolio, first of the Python category. It analyses customer purchasing behaviour in a real e-commerce marketplace: how often people buy, how value is distributed, how customers split into RFM segments, and which categories and states drive revenue. The code is a small, tested package (`src/`) with executed notebooks and generated charts, not a single script.

## 🎯 Business Problem

A marketplace needs to know *who* its customers are behaviourally:

- What share of customers ever comes back?
- How concentrated is customer value?
- Which segments deserve retention budget?
- Which categories and states carry revenue?

## 🎯 Objectives

- Build a reproducible Python pipeline (load → clean → analyse → visualise → report).
- Apply RFM segmentation with quintile scoring.
- Produce tested, documented modules instead of a monolith.
- Generate charts and a summary report automatically.

## ❓ Business Questions

1. What are the order volume, customer count and revenue?
2. What is the repeat-purchase rate and orders-per-customer distribution?
3. How is customer value distributed (CLV concentration)?
4. Which RFM segments exist, and how do they differ?
5. Which categories and states dominate revenue?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/olist_customer_orders.csv` (extract) |
| Source | Olist Brazilian e-commerce public dataset |
| Origin | Hugging Face: `SuhasGholkar/olist-db` (`olist.sqlite`) |
| Extraction | `Scripts/extract_dataset.py` (SQL extract, documented) |
| Raw rows | 99,441 orders × 10 columns |
| Clean rows | 98,201 |
| Customers | 94,985 (`customer_unique_id`) |
| Period | 2016-09 → 2018-10 |
| License | Public research dataset |

The extract is committed (small); the 199 MB source is not. Regenerate with the README command.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · pytest · Jupyter (nbformat / nbconvert).

## 📁 Folder Structure

```text
11_Customer_Purchase_Behavior_Analysis/
├── Dataset/
│   ├── raw/olist_customer_orders.csv
│   └── processed/
├── notebooks/
│   ├── 01_data_understanding.ipynb   (executed)
│   └── 02_rfm_analysis.ipynb          (executed)
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── analysis.py
│   └── visualization.py
├── Scripts/
│   └── extract_dataset.py
├── outputs/
│   ├── charts/            (7 PNGs)
│   ├── processed_data/    (customers, rfm, orders_clean)
│   └── reports/analysis_summary.md
├── tests/
│   └── test_analysis.py   (7 tests)
├── run_analysis.py
├── requirements.txt
├── Documentation/
└── README.md
```

---

## 🧹 Data Cleaning (logged in the report)

| Rule | Rows |
|---|---|
| Raw orders | 99,441 |
| Duplicate orders removed | 0 |
| Invalid order statuses removed (canceled/unavailable…) | 1,239 |
| Orders without payment value | 1 |
| **Clean** | **98,201** |

Every rule is implemented in `src/data_cleaning.py` and recorded in `outputs/reports/analysis_summary.md`.

---

## 🔬 Analysis Methodology

1. **Customer table** (`analysis.customer_table`): one row per person with orders, monetary value, first/last order, recency and state.
2. **RFM scoring** (`analysis.rfm_scores`): quintile scores (R recency-reversed, F orders, M monetary) and six segment labels.
3. **Summary tables**: orders distribution, monthly revenue, top states, top categories, segment summary.
4. **Visualisation** (`src/visualization.py`): 7 themed charts saved to `outputs/charts/`.
5. **Tests** (`tests/test_analysis.py`): revenue preservation, unique ids, score ranges, segment coverage.

---

## 📈 Key Results (verified run output)

| Metric | Value |
|---|---:|
| Orders | 98,201 |
| Customers | 94,985 |
| Revenue | R$ 15,738,448.91 |
| Average order value | R$ 160.27 |
| Repeat customers | 2,887 |
| **Repeat rate** | **3.04%** |
| Avg orders / customer | 1.034 |
| Avg lifetime value | R$ 165.69 |

### RFM segments
| Segment | Customers | Avg monetary | Avg recency (d) |
|---|---:|---:|---:|
| At risk (was valuable) | 22,743 | R$ 167.74 | 400 |
| Needs attention | 18,997 | R$ 156.98 | 225 |
| Hibernating | 15,251 | R$ 163.10 | 401 |
| Loyal / promising | 15,230 | R$ 165.14 | 96 |
| Champions | 15,157 | R$ 177.61 | 95 |
| New | 7,607 | R$ 163.91 | 96 |

### Top categories by revenue
health_beauty R$ 1,438,426 · watches_gifts R$ 1,299,702 · bed_bath_table R$ 1,242,110 · sports_leisure R$ 1,146,781 · computers_accessories R$ 1,050,881

## 🔑 Key Findings

1. **Retention is the constraint**: only 3.04% of customers order twice (2,887 of 94,985).
2. **The base is polarised by recency**: ~23k "at risk" and 15k "hibernating" customers vs 15k champions - most value is dormant.
3. **Monetary differences are small across segments** (R$ 157–178): the segments differ mainly in *when* people last bought, not in how much.
4. **Revenue is category-flat**: top category = 9.1% of revenue.
5. Average order value is R$ 160 and the average customer buys 1.03 orders - essentially single-purchase behaviour.

## 💼 Business Recommendations

1. Reactivation campaigns for "At risk" + "Hibernating" (38k customers).
2. Nurture "New" customers within 90 days (they are the only recoverable growth path at a 3% repeat rate).
3. Reward Champions (15k) with loyalty benefits to protect their spend.
4. Focus category marketing on health_beauty and watches_gifts, but keep breadth.
5. Measure attempt-to-repeat uplift with a controlled test, not just revenue.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\03_Python_Data_Analysis\11_Customer_Purchase_Behavior_Analysis
python -m pip install --user pandas numpy matplotlib seaborn pytest nbformat jupyter
```

## ▶️ Execution

```powershell
# dataset is committed; to regenerate it:
python Scripts\extract_dataset.py --source <path-to-olist.sqlite>

python run_analysis.py                     # full pipeline + charts + report
python -m pytest tests -q                  # 7 tests
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/01_data_understanding.ipynb"
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/02_rfm_analysis.ipynb"
```

## 📋 Results

7 pytest tests pass; both notebooks execute end-to-end; the pipeline writes 7 charts, 3 processed CSVs and a summary report.

## ⚠️ Limitations

- No cost data: monetary value is revenue, not profit.
- RFM quintiles are relative to this customer base (not absolute standards).
- Recency is measured from the dataset's last order, not today.
- The marketplace's repeat rate is inherently low (one-off purchases common in this dataset).

## 🚀 Future Improvements

- Probabilistic CLV (BG/NBD) with `lifetimes`.
- Cohort retention views in the notebooks.
- Interactive Plotly dashboard.
- Power BI version (Project 28).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
