<div align="center">

# 🌍 Global Sales Visualization

### An interactive visualization project on the Global Superstore — 51,290 orders across 147 countries and 7 markets (2011–2014), rendered as 9 static charts plus 2 standalone Plotly HTML dashboards (choropleth map + interactive trend dashboard).

![Python](https://img.shields.io/badge/Python-Plotly%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-9%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 19 of the 50-project portfolio (first of the Data Visualization category). It turns a raw 51,290-row global orders extract into a coherent visual story: where the money is made, which countries and markets matter, how the business grew year over year, and where discounting destroys margin.

## 🎯 Business Problem

A global retailer needs a visual reporting layer for leadership:

- Which markets and countries drive revenue and profit?
- How has the business grown, and is growth accelerating?
- Where are the money-losing segments, countries and discount bands?
- Can leadership explore the data themselves (interactive charts)?

## 🎯 Objectives

- Build a validated data-loading layer (encoding, schema, date checks).
- Produce publication-quality static charts (Matplotlib/Seaborn).
- Produce standalone interactive charts (Plotly HTML — no server needed).
- Reconcile every aggregate with source totals (tests).
- Document findings and limitations.

## ❓ Business Questions

1. Which market and country contribute the most sales and profit?
2. What does the 2011–2014 growth trajectory look like?
3. Which categories/sub-categories and segments matter most?
4. How do discounts relate to profit margin?
5. How do shipping modes differ in volume and cost?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/GlobalSuperstore-Orders.csv` (latin-1 encoded) |
| Source | Global Superstore orders extract (public dataset mirror, Hugging Face `lazerbrainzz/GlobalSuperStore`) |
| Rows | 51,290 orders × 24 columns |
| Period | 2011-01-01 → 2014-12-31 (48 months) |
| Coverage | 147 countries · 7 markets (APAC, Africa, Canada, EMEA, EU, LATAM, US) |
| Totals | Sales **$12,642,502** · Profit **$1,467,457** (11.6% margin) |

Known data-quality note: `Postal Code` is missing on 41,296 rows (80%) — it is not used in any analysis.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · Plotly · pytest · Jupyter.

## 📁 Folder Structure

```text
19_Global_Sales_Visualization/
├── Dataset/raw/GlobalSuperstore-Orders.csv
├── src/
│   ├── data_loader.py      # latin-1 load + schema/date validation
│   ├── analysis.py         # 9 aggregation functions
│   └── visualization.py    # 9 PNG charts + 2 Plotly HTML charts
├── notebooks/global_sales_visualization.ipynb   (executed)
├── outputs/charts/         # 9 PNG + 2 HTML
├── outputs/processed_data/ # by_market, top_countries, yearly_growth, by_country
├── outputs/reports/analysis_summary.md
├── tests/test_analysis.py  # 9 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Load & validate** — latin-1 decoding, exact 24-column schema check, chronological sort, date-range check (2011–2014).
2. **Aggregate** — by market, country, month/year, category matrix, segment, shipping mode, discount band.
3. **Visualize** — 9 static charts for reports + 2 standalone HTML files for exploration.
4. **Verify** — tests assert that market totals reconcile to the grand total, monthly totals reconcile, and segment shares sum to 100%.

---

## 📈 Key Results (verified run output)

### Markets
| Market | Sales | Profit | Margin % |
|---|---:|---:|---:|
| **APAC** | $3,585,744 | $436,000 | 12.16 |
| EU | $2,938,089 | $372,830 | 12.69 |
| US | $2,297,201 | $286,397 | 12.47 |
| LATAM | $2,164,605 | $221,643 | 10.24 |
| EMEA | $806,161 | $43,898 | **5.45** |
| Africa | $783,773 | $88,872 | 11.34 |
| Canada | $66,928 | $17,817 | **26.62** |

### Yearly growth
| Year | Sales | YoY |
|---|---:|---:|
| 2011 | $2,259,451 | — |
| 2012 | $2,677,439 | +18.5% |
| 2013 | $3,405,746 | +27.2% |
| 2014 | $4,299,866 | +26.3% |

## 🔑 Key Findings

1. **APAC is the largest market** ($3.59M, 28% of global sales); Canada is tiny but by far the most profitable (26.6% margin).
2. **EMEA is the problem market**: $806K sales but only 5.45% margin — roughly half the global average.
3. **Growth is strong and accelerating**: 4-year CAGR ≈ 24%, with 2014 sales nearly double 2011.
4. **The discount–margin relationship is visibly negative**: orders discounted ≥50% cluster at or below zero margin.
5. **Technology and Furniture dominate the sales heatmap**, with phones/copiers the top sub-categories.
6. **Standard Class carries the volume** while Same Day is the costliest per order — visible in the dual-axis chart.

## 💼 Business Recommendations

1. **Fix EMEA**: audit pricing/discount policy there — it earns half the margin of other markets.
2. **Scale Canada carefully**: high margin but only 0.5% of sales; test whether it can absorb more volume.
3. **Cap structural discounts ≥50%** unless they clear a margin hurdle.
4. **Use the interactive map/dashboard for monthly business reviews** — leaders can hover, zoom and drill in without analyst help.
5. **Keep the reconciliation tests in CI** so future data refreshes can't silently break the numbers.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\05_Data_Visualization\19_Global_Sales_Visualization
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/global_sales_visualization.ipynb"
```

Open `outputs/charts/10_interactive_map.html` and `11_interactive_dashboard.html` in any browser (Plotly loaded from CDN).

## 📋 Results

- 9 tests pass (shape, date range, market coverage, reconciliation, growth).
- Notebook executes end-to-end with inline charts.
- 11 charts produced: `01_sales_by_market.png` … `09_ship_modes.png`, `10_interactive_map.html`, `11_interactive_dashboard.html`.

## ⚠️ Limitations

- The dataset is a public sample extract, not a live warehouse — figures are illustrative.
- The choropleth uses country-name matching; a few very small territories may not render.
- Order-level scatter is sampled (4,000 points) for figure readability.
- `Postal Code` is 80% missing, so no postcode-level analysis is possible.
- Plotly HTML files load the library from CDN — offline viewing needs `include_plotlyjs=True` regeneration.

## 🚀 Future Improvements

- Add a full Plotly Dash/Streamlit app version.
- Cohort/retention view per customer.
- Forecast overlay (ties into Project 18's methodology).
- Power BI version of the same story (Project 22).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
