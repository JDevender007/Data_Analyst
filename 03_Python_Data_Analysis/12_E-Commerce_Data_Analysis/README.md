<div align="center">

# 🛒 E-Commerce Data Analysis

### A modular Python analytics project on 39,568 real retail invoices (£19.68M, 43 countries) with interactive Plotly visualizations — revenue trends, country performance, weekday patterns, order-value distribution and product concentration.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20NumPy%20%C2%B7%20Plotly-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-7%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 12 of the 50-project portfolio (Python category). It analyses the invoice grain of a UK online retailer (public Online Retail II data, same source as Project 01 but analysed in Python with interactive Plotly output instead of Excel). The code is a tested package with a reproducible pipeline and standalone HTML charts.

## 🎯 Business Problem

- How do revenue, orders and average order value evolve month to month?
- Where does revenue come from geographically, and how concentrated is it?
- When (weekday) do orders happen?
- What does a typical order look like (value distribution)?
- How concentrated is the product catalogue?

## 🎯 Objectives

- Load and validate invoice-level data.
- Compute trends, segment tables and distributions in reusable functions.
- Produce interactive Plotly charts as standalone HTML.
- Test the pipeline with pytest.
- Document findings.

## ❓ Business Questions

1. What are the headline volume and value metrics?
2. What are the monthly revenue / order / AOV trends over 25 months?
3. Which countries dominate, and what share is the UK?
4. Which weekday is busiest?
5. How skewed is the invoice value distribution?
6. How concentrated is product revenue?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/invoice_data.csv` (39,568 invoices), `product_top100.csv` |
| Source | Online Retail II (UCI ML Repository ID 502) |
| URL | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| Extraction | Invoice-level extract built with documented cleaning rules (see Project 01's pipeline: duplicates, cancellations, non-product codes and invalid lines removed from 1,067,371 raw rows) |
| Period | 2009-12 → 2011-12 (25 months) |
| Customers | 5,861 |
| Countries | 43 |
| Revenue | £19,675,940.59 |
| License | CC BY 4.0 |

`invoice_data.csv` columns: invoice, invoice_date, year, month, weekday, country, customer_id, units, revenue, lines. `product_top100.csv`: stock_code, description, revenue, units, orders.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Plotly (Express + graph objects) · pytest · nbformat/nbconvert.

## 📁 Folder Structure

```text
12_E-Commerce_Data_Analysis/
├── Dataset/raw/            # invoice + product extracts (committed)
├── src/
│   ├── data_loader.py      # loading + validation (unique invoices, non-negative revenue)
│   ├── analysis.py         # trends, countries, weekday, distribution, metrics
│   └── visualization.py    # 8 Plotly figures -> HTML
├── notebooks/
│   └── ecommerce_analysis.ipynb   (executed)
├── outputs/
│   ├── charts/             # 8 interactive HTML charts
│   ├── processed_data/     # 6 tables
│   └── reports/analysis_summary.md
├── tests/test_analysis.py  # 7 tests
├── run_analysis.py
├── requirements.txt
└── README.md
```

---

## 🧹 Data Cleaning

The invoice extract was produced from 1,067,371 raw lines with the documented rules of Project 01 (34,335 duplicates, 19,104 cancellations, 4,275 missing product identity, 4,444 non-product codes, 1,727 invalid quantity/price removed). The loader here additionally validates schema, invoice uniqueness and non-negative revenue, and derives the true `year_month` axis (the raw `month` column has no year).

---

## 🔬 Analysis Methodology

1. `load_invoices()` validates and types the extract.
2. `analysis.order_trends()` aggregates by year-month: orders, revenue, units, AOV.
3. Country tables: top 10 by revenue and a top-5 + "other" share table.
4. Weekday pattern, invoice value bands, product concentration.
5. `visualization.make_all()` renders 8 interactive HTML charts.
6. `run_analysis.py` writes processed tables + summary report.

---

## 📈 Key Results (verified run output)

| Metric | Value |
|---|---:|
| Invoices | 39,568 |
| Customers | 5,861 |
| Countries | 43 |
| Revenue | £19,675,940.59 |
| Units | 11,188,234 |
| Average order value | £497.27 |
| Median order value | £301.12 |
| Months covered | 25 |
| Top product | Regency Cakestand 3 Tier (£330,590.32) |
| Top-5 products' share of top-100 revenue | 19.97% |

## 🔑 Key Findings

1. **Average order (£497) is 65% above the median (£301)** - the distribution is right-skewed by wholesale orders.
2. **The UK dominates geography** (see the country chart; £16.8M = 85.5% from the underlying data), with EIRE and the Netherlands the largest overseas markets.
3. **November is the peak month in both years** (Black Friday / pre-Christmas).
4. **Product revenue is dispersed** - the top 5 of the top-100 products make only 20% of that extract's revenue.
5. Weekday pattern shows activity concentrated on working days.

## 💼 Business Recommendations

1. Report median as well as average order value - the average hides typical customers.
2. Treat the UK as the core and EIRE/NL as the growth markets.
3. Plan capacity around the November peak.
4. Segment wholesale orders (1k+ invoices) from retail ones - they distort averages.
5. Use interactive HTML charts in stakeholder reviews (drill by hover, filter by legend).

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\03_Python_Data_Analysis\12_E-Commerce_Data_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python run_analysis.py                # tables + 8 HTML charts + report
python -m pytest tests -q             # 7 tests
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/ecommerce_analysis.ipynb"
```

Open any file in `outputs/charts/` in a browser for the interactive version.

## 📋 Results

7 tests pass; the notebook executes end-to-end; 8 interactive charts and 6 processed tables are generated deterministically.

## ⚠️ Limitations

- Revenue only (no cost/profit in the source).
- Invoice extract limited to Top-100 product table for product analysis.
- Plotly HTML needs a browser (kaleido not installed for PNG export).
- Same public source as Project 01 - different analysis, different tooling.

## 🚀 Future Improvements

- Add a Dash/Streamlit interactive app.
- Add a month × country heatmap.
- Connect to the full transaction table for basket analysis.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
