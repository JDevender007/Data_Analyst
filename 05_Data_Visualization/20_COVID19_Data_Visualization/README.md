<div align="center">

# 🦠 COVID-19 Data Visualization

### A pandemic-scale visualization project on the Johns Hopkins / OWID daily dataset — 233,593 country-day records, 218 countries, 2020-01-22 → 2023-03-09 — rendered as 9 static charts plus 2 standalone interactive Plotly HTML files (choropleth + log-scale trend explorer).

![Python](https://img.shields.io/badge/Python-Plotly%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-10%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 20 of the 50-project portfolio (second of the Data Visualization category). It turns the full Johns Hopkins COVID-19 time series (maintained by Our World in Data) into a visual narrative: the global wave structure, the country rankings, the continent split, and where fatality rates diverged from the global average.

## 🎯 Business Problem

Public-health teams and journalists need a reproducible visual report:

- What did the pandemic's trajectory look like globally (cases and deaths)?
- Which countries carried the largest burden — in absolute and per-capita terms?
- How did the burden split across continents?
- Which countries had anomalously high or low fatality rates?
- Can non-technical users explore the curves themselves?

## 🎯 Objectives

- Load and validate 233K+ rows (schema, date range, aggregate filtering, negative-count corrections).
- Reconcile country sums against the known global totals.
- Build 9 publication-quality static charts and 2 standalone interactive HTML charts.
- Verify everything with tests.

## ❓ Business Questions

1. What does the global cumulative curve (log scale) and wave structure look like?
2. Which 15 countries top cases and deaths?
3. What share of cases did each continent carry?
4. How do cumulative trajectories of the top 10 countries compare?
5. Where does the case fatality rate deviate from the ~1% global average?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/jhu_full_data.csv` (248,346 rows × 10 cols) + `jhu_locations.csv` (continent, population) |
| Source | Johns Hopkins CSSE COVID-19 time series, redistributed by Our World in Data (`public/data/jhu/`) |
| Period | 2020-01-22 → 2023-03-09 (1,113 days) |
| Coverage | 231 locations → **218 real countries** after filtering aggregates (World/continent rows removed via the locations merge) |
| Global totals | **674,878,978 cases · 6,844,081 deaths (CFR 1.01%)** |

Data-quality handling (documented, not hidden):
- `new_deaths` has 19,838 nulls (mostly early 2020 reporting) → filled with 0 after clip.
- Negative daily counts from reporting corrections → clipped to 0.
- North Korea's official tally (1 case, 6 deaths) is a known reporting anomaly.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · Plotly · pytest · Jupyter.

## 📁 Folder Structure

```text
20_COVID19_Data_Visualization/
├── Dataset/raw/
│   ├── jhu_full_data.csv        # daily cases/deaths per location
│   └── jhu_locations.csv        # continent + population
├── src/
│   ├── data_loader.py           # merge, aggregate filtering, null/negative handling
│   ├── analysis.py              # world series, rankings, CFR, continent & monthly matrices
│   └── visualization.py         # 9 PNG + 2 Plotly HTML
├── notebooks/covid19_visualization.ipynb   (executed)
├── outputs/charts/              # 11 charts
├── outputs/processed_data/      # country_totals, world_daily, continent_totals
├── outputs/reports/analysis_summary.md
├── tests/test_analysis.py       # 10 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Load & validate** — required columns, non-empty, date sort; merge locations for continent/population; filter to real countries; fill nulls; clip negative corrections.
2. **Aggregate** — daily global sums with 7-day moving averages; latest country totals; continent roll-ups; monthly matrices for the top 15.
3. **Visualize** — 9 static charts for reports + 2 standalone HTML files for exploration.
4. **Verify** — country-summed global totals must land within 2% of JHU's published World totals.

---

## 📈 Key Results (verified run output)

### Top 5 countries by cases
| Country | Cases | Deaths | CFR % | Cases/M |
|---|---:|---:|---:|---:|
| United States | 103,802,702 | 1,123,836 | 1.08 | 306,845 |
| India | 44,690,738 | 530,779 | 1.19 | 31,535 |
| France | 39,701,767 | 165,204 | 0.42 | 585,460 |
| Germany | 38,249,060 | 168,935 | 0.44 | 458,788 |
| Brazil | 37,076,053 | 699,276 | 1.89 | 172,196 |

### Continent share of global cases
Europe 36.8% · Asia 31.0% · North America 18.2% · South America 10.1% · Oceania 2.1% · Africa 1.9%

## 🔑 Key Findings

1. **Four clear global waves** are visible in the daily chart (Mar 2020, Jan 2021, Jan 2022/Omicron, Apr 2022) with the 7-day average.
2. **The US alone accounted for ~15%** of global cases (103.8M) and 1.12M deaths.
3. **Per-capita rankings flip the story**: France leads at 585K cases per million vs India's 31K — testing intensity and demographics drive reported numbers.
4. **Europe + Asia = 68% of all cases**; Africa's reported share (1.9%) is far below its population share, indicating under-testing rather than low spread.
5. **CFR varies 40× across countries**: Yemen 18.1% (min 10k cases) vs France 0.42% — health-system capacity, age structure and counting methods dominate.
6. **The log-scale cumulative view** makes early-pandemic exponential growth legible in a way linear axes hide.

## 💼 Business Recommendations

1. Use `10_interactive_map.html` for per-capita comparisons — absolute counts mislead for cross-country decisions.
2. Pair every case count with a CFR or per-million figure in reporting.
3. Treat Africa's and North Korea's numbers as lower bounds in any analysis.
4. The wave chart is the default briefing slide: it answers "where are we?" in one picture.
5. Keep the aggregate-filtering tests in CI — re-downloading the raw file must never reintroduce "World" rows.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\05_Data_Visualization\20_COVID19_Data_Visualization
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/covid19_visualization.ipynb"
```

## 📋 Results

- 10 tests pass (shape, aggregate filtering, negative-count handling, date range, global totals within 2%, rankings, CFR bounds, continent shares, matrix shape).
- Notebook executes end-to-end with inline chart + interactive map.
- 11 charts: `01_global_cumulative.png` … `09_cfr_bar.png`, `10_interactive_map.html`, `11_interactive_trends.html`.

## ⚠️ Limitations

- Reported cases understate true infections (testing capacity varies widely) — the README's charts show *confirmed* cases only.
- Country-summed totals differ ~0.2% from JHU's published World row (small territories/International rows filtered out); the test allows 2%.
- CFR is a crude ratio — it ignores lag between cases and deaths and asymptomatic cases.
- The dataset ends 2023-03-09; it is a historical snapshot, not a live feed.
- Interactive HTML files load Plotly from CDN (offline viewing needs `include_plotlyjs=True`).

## 🚀 Future Improvements

- Vaccination and excess-mortality layers (OWID also publishes these).
- Animated wave progression (frame-by-frame choropleth).
- Per-age-group breakdowns where available.
- Streamlit app version with user-selected countries.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
