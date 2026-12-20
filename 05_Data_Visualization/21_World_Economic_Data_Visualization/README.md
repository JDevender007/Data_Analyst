<div align="center">

# 🌍 World Economic Data Visualization

### A global-economy visualization project on live World Bank data — 5 indicators (GDP, growth, population, inflation, unemployment), 214 economies, 2000–2024 — rendered as 9 static charts plus 2 standalone interactive Plotly HTML files (GDP-per-capita choropleth + growth trend explorer).

![Python](https://img.shields.io/badge/Python-Plotly%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-11%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 21 of the 50-project portfolio (final project of the Data Visualization category). It pulls economic indicators straight from the **World Bank API v2** (no key required) with a reproducible fetch script, then visualises the world economy: who is rich, who is growing, where inflation and unemployment bite, and how 25-year growth compounds.

## 🎯 Business Problem

Policy teams, journalists and investors need a reproducible visual report of the global economy:

- Which economies dominate world GDP, and how is output split by region?
- How did major economies grow through the 2008 crisis and COVID-19?
- Where do wealth and growth diverge (rich-but-slow vs poor-but-fast)?
- Which countries face high inflation or unemployment?
- Can non-technical users explore the maps and curves themselves?

## 🎯 Objectives

- Fetch 5 indicators for 266 entities from the World Bank API into versioned CSVs.
- Validate and join metadata correctly (aggregate filtering, code-system mismatch).
- Build 9 publication-quality static charts and 2 standalone interactive HTML charts.
- Verify everything with tests.

## ❓ Business Questions

1. What are the top 15 economies and each region's share of world GDP?
2. How have GDP growth paths diverged across major economies since 2000?
3. Which countries are in the "high growth" vs "stagnation" quadrants?
4. What does the latest inflation vs unemployment landscape look like?
5. How does GDP per capita map across the world?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/wb_countries.csv` + `wb_gdp_usd / gdp_growth / population / inflation / unemployment .csv` |
| Source | World Bank API v2 (`api.worldbank.org/v2`), fetched by `Scripts/fetch_worldbank.py` |
| Period | 2000–2024 |
| Coverage | 296 entities → **214 real countries** after removing aggregates (World, income groups) |
| Global GDP | **$111.07 T** (sum of latest country values); US $29.30T, China $18.73T |

Data-quality handling (documented, not hidden):
- Indicator endpoint returns World Bank's internal 2-char codes while `/country` returns ISO-3 → joined on canonical WB names instead (264 matches).
- Aggregates (`region == "Aggregates"`) filtered out of the country list; indicator rows without a country match drop out naturally.
- Null indicator values (3.1% of GDP cells) dropped per-analysis, never filled.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · Plotly · pytest · Jupyter · World Bank API.

## 📁 Folder Structure

```text
21_World_Economic_Data_Visualization/
├── Dataset/raw/
│   ├── wb_countries.csv         # region + income metadata (296 entities)
│   ├── wb_gdp_usd.csv           # NY.GDP.MKTP.CD
│   ├── wb_gdp_growth.csv        # NY.GDP.MKTP.KD.ZG
│   ├── wb_population.csv        # SP.POP.TOTL
│   ├── wb_inflation.csv         # FP.CPI.TOTL.ZG
│   └── wb_unemployment.csv      # SL.UEM.TOTL.ZS
├── Scripts/fetch_worldbank.py   # reproducible API fetch (retries, all indicators)
├── src/
│   ├── data_loader.py           # load, validate, join metadata, latest values
│   ├── analysis.py              # rankings, region shares, growth, CAGR, matrices
│   └── visualization.py         # 9 PNG + 2 Plotly HTML
├── notebooks/world_economic_visualization.ipynb   (executed)
├── outputs/charts/              # 11 charts
├── outputs/processed_data/      # top_gdp, region_share, gdp_per_capita, cagr
├── outputs/reports/analysis_summary.md
├── tests/test_analysis.py       # 11 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Fetch** — `Scripts/fetch_worldbank.py` pulls country metadata + 5 indicators (2000:2024) with retries into `Dataset/raw/`.
2. **Load & validate** — filter aggregates, join metadata on canonical names, restrict to 2000–2024, one-latest-value-per-country helper.
3. **Aggregate** — top-15 rankings, region shares, GDP-per-capita, 25-year CAGR, inflation heatmap, growth series for major economies.
4. **Visualize** — 9 static charts for reports + 2 standalone HTML files for exploration.
5. **Verify** — 11 tests covering aggregate exclusion, joins, rankings, share sums, COVID-year growth signs, CAGR bounds.

---

## 📈 Key Results (verified run output)

### Top 5 economies
| Country | GDP | Region | GDP/capita |
|---|---:|---|---:|
| United States | $29.30T | North America | $86,170 |
| China | $18.73T | East Asia & Pacific | $13,293 |
| Germany | $4.75T | Europe & Central Asia | $56,855 |
| Japan | $4.19T | East Asia & Pacific | $33,797 |
| India | $3.76T | South Asia | $2,591 |

### Regional GDP share
North America 28.4% · East Asia & Pacific 28.3% · Europe & Central Asia 26.6% · Latin America 6.3% · MENA 4.6% · South Asia 3.9% · Sub-Saharan Africa 1.8%

## 🔑 Key Findings

1. **The US and China alone ≈ 43% of world GDP** ($48T of $111T); the top 3 regions hold 83%.
2. **COVID-19 is visible as a synchronized dip** in 2020 — the US and India shrank while China still grew.
3. **Per-capita vs growth diverge**: the richest countries (US $86K/capita) grow moderately; the fastest 25-year compounders are frontier economies — Guyana 15.9%, Mongolia 13.5%, Ethiopia 12.8% CAGR.
4. **Sub-Saharan Africa holds 15% of the world's people but 1.8% of GDP** — the starkest inequality in the dataset.
5. **Inflation vs unemployment scatter** shows no clean Phillips-curve line across countries — institutions and structure dominate.
6. **India's GDP/capita ($2,591) is 33× below the US** despite being the #5 economy — scale vs depth in one picture.

## 💼 Business Recommendations

1. Use `10_interactive_gdp_map.html` for any per-capita discussion — absolute GDP flatters large populations.
2. Pair growth rates with CAGR (`08_cagr_quadrant.png`) — a single strong year is not a trend.
3. Treat region shares as concentration risk: three regions drive 83% of output.
4. Inflation and unemployment must be read per-country with local context; the global scatter is a starting point, not a model.
5. Re-run `Scripts/fetch_worldbank.py` periodically — the API is free and the pipeline is idempotent.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\05_Data_Visualization\21_World_Economic_Data_Visualization
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python Scripts/fetch_worldbank.py     # refresh data from the World Bank API
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/world_economic_visualization.ipynb"
```

## 📋 Results

- 11 tests pass (aggregate exclusion, indicator loads, latest-value uniqueness, region shares = 100%, COVID-year growth signs, GDP/capita sanity, CAGR bounds, heatmap clipping, unemployment scope).
- Notebook executes end-to-end with inline chart + interactive map.
- 11 charts: `01_top15_gdp.png` … `09_inflation_vs_unemployment.png`, `10_interactive_gdp_map.html`, `11_interactive_growth_trends.html`.

## ⚠️ Limitations

- GDP is current US$ — exchange-rate swings move rankings independent of real output (growth chart uses constant-price % to compensate).
- Latest year varies by indicator and country (shown as `value_year`); 2024 is provisional for many.
- The API's 2-char vs ISO-3 code mismatch means the join is name-based — renames upstream would break the fetch (tests catch it).
- Aggregates are excluded, so the "global GDP" total slightly differs from the World Bank's World aggregate.
- Interactive HTML files load Plotly from CDN (offline viewing needs `include_plotlyjs=True`).

## 🚀 Future Improvements

- Debt-to-GDP and trade indicators (API supports hundreds more).
- Animated GDP-ranking race 2000→2024.
- Income-group small multiples and slope charts.
- Streamlit app with indicator picker.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
