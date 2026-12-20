<div align="center">

# 🛍️ Marketing Analytics Dashboard (Power BI)

### A hand-authored Power BI project in developer mode (PBIP) on the UCI Online Shoppers extract — TMDL semantic model (Session grain + Month/VisitorType/TrafficType dimensions, 8 DAX measures) and a one-page PBIR marketing report with 10 visuals, all plain-text and validated without Power BI Desktop.

![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-40%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📌 Overview

Project 25 of the 50-project portfolio (fourth project of the Power BI category). A growth team needs one trustworthy view of **on-site shopper behaviour**: how many sessions arrive, which of them actually buy, what intent looks like before the purchase, and which months and audiences carry it. The deliverable is a **Power BI project in developer mode** — `MarketingAnalytics.pbip` opens in Power BI Desktop, but every artifact (semantic model in **TMDL**, report in **PBIR**) is plain text, so the whole model and report are version-controlled, diffable and testable in CI, with no `.pbix` binary anywhere.

The analytical headline: **intent concentrates.** Only **22.1%** of sessions touch a page with any value, and those sessions carry **80.6%** of all 1,908 purchases. The dashboard is designed around that split rather than around raw traffic volume.

## 🎯 Business Problem

- Marketing reports usually lead with sessions and clicks, but volume is not the lever — the team needed to see *which sessions intend to buy*.
- Returning visitors are 86% of traffic yet convert at roughly half the rate of new ones; without a visitor cut that contradiction is invisible.
- Conversion swings ~15× between months (Nov 25.4% vs Feb 1.6%), so any across-the-year average misleads planning.
- Traffic-source codes are anonymised by UCI; a dashboard must stay honest and not invent channel names.
- The model needed to be verifiable (grain, derived columns, measure logic) without opening Power BI Desktop.

## 🎯 Objectives

- Load the raw CSV through an M path parameter (`DataPath`) so the model is portable and refreshable.
- Build a dimensional semantic model: `Session` grain fact + `Month`, `VisitorType`, `TrafficType` dimensions, 3 relationships, 8 DAX measures.
- Derive `Converted`, `Total Pages`, `Total Duration` and `Page Value Band` in M, and make `Month Name` sort chronologically via `sortByColumn`.
- Author a single-page marketing report: 4 KPI cards, month conversion chart, page-value band chart, visitor donut, traffic table and month slicer.
- Validate everything (TMDL structure, PBIR bindings, canvas layout, pinned totals) with 40 pytest checks and `pbir validate --all`.

## ❓ Business Questions

1. How many sessions arrive, and what share converts?
2. Does page value separate buyers from browsers before the purchase happens?
3. How much does seasonality move conversion, and which month is the peak?
4. Are new visitors more or less valuable than returning ones?
5. Which engagement signals (exit rate, page depth) track conversion?
6. Which traffic sources are busy, and which are actually good?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/online_shoppers_intention.csv` (12,330 × 18) |
| Source | UCI ML Repository — Online Shoppers Purchasing Intention (id 468), mirrored on Hugging Face |
| Grain | One row per user session on an e-commerce site (one year of traffic) |
| Sessions | **12,330** |
| Conversions | **1,908** (conversion rate **15.47%**) |
| Months observed | 10 of 12 (no January or April in the extract) |
| Traffic sources | 20 anonymised codes |
| Missing values | 0 |

Data-quality handling (documented, not hidden):
- **125 exact-duplicate rows kept**: sessions can genuinely share identical feature vectors (especially short zero-page sessions), and UCI documents no de-duplication rule.
- **Month normalisation**: the raw file mixes `June` with 3-letter labels; the M query and `src/data_loader.py` normalise to `Jun` so joins cannot drop rows.
- **Anonymised codes**: OperatingSystems / Browser / Region / TrafficType have no public mapping, so the model labels them `Traffic source N` instead of inventing channel names.
- **Calendar-complete dimension**: the Month dimension holds all 12 months; January and April slice to blank measures by design.

**Provenance note:** an earlier candidate dataset (a 200k-row marketing campaign extract) was profiled and rejected before modelling: ROI was uniform noise ([2, 8], std 1.73), every group mean matched to ±0.04%, and no variable correlated with any other (|r| < 0.01). A dashboard built on it would have displayed fabricated "insights", so it was replaced with the UCI extract, which has genuine row-level signal.

## 🛠️ Technologies

Power BI Developer Mode (PBIP) · TMDL · PBIR · `pbir` CLI · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
25_Marketing_Analytics_Dashboard/
├── Dataset/raw/
│   ├── online_shoppers_intention.csv   # 12,330 sessions x 18 columns
│   ├── data_dictionary.md              # column meanings + derived definitions
│   └── SOURCE_README.md                # licence / provenance stub
├── MarketingAnalytics.pbip             # Power BI project entry point
├── MarketingAnalytics.SemanticModel/   # TMDL model (plain text)
│   └── definition/
│       ├── model.tmdl                  # refs, culture, data-access options
│       ├── database.tmdl               # compatibilityLevel 1550
│       ├── relationships.tmdl          # 3 relationships (GUID-named)
│       ├── expressions.tmdl            # DataPath M parameter
│       └── tables/                     # Session (22 cols + 8 measures), Month (4),
│                                       # VisitorType (2), TrafficType (2)
├── MarketingAnalytics.Report/          # PBIR report (plain text)
│   └── definition/pages/c7b2e9d4…/      # "Marketing Dashboard": 10 visuals
├── src/
│   ├── data_loader.py                  # CSV load + derived columns + star schema
│   ├── analysis.py                    # KPIs, cuts, page-value concentration
│   ├── model_validator.py             # TMDL + PBIR parser and structural validator
│   └── visualization.py               # 8 charts incl. dashboard layout preview
├── notebooks/marketing_analysis.ipynb  # (executed, 0 errors)
├── outputs/charts/                    # conversion_by_month, visitor_conversion,
│                                       # page_value_bands, page_value_concentration,
│                                       # exit_rate_vs_conversion, traffic_conversion,
│                                       # depth_vs_conversion, dashboard_layout
├── outputs/processed_data/            # kpis.json, month_summary, visitor_summary,
│                                       # traffic_summary, page_value_bands
├── outputs/reports/analysis_summary.md
├── tests/test_project.py              # 40 tests (data + TMDL + PBIR layers)
├── run_analysis.py
└── requirements.txt
```

---

## ⚙️ Methodology

1. **Acquire** — download the UCI extract into `Dataset/raw/` so the repo is self-contained (real public data, no synthetic rows).
2. **Profile before modelling** — distribution, correlation and group-mean checks; a dataset with no row-level signal is rejected rather than dressed up.
3. **Model (TMDL)** — `Session` grain (22 columns = 4 keys + 14 raw measures + 4 derived) built by an M query that normalises months and flags, derives `Converted` / `Total Pages` / `Total Duration` / `Page Value Band` and renames columns; `Month` (12 rows, `sortByColumn` on Month Name), `VisitorType` (3) and `TrafficType` (20) dimensions; 3 one-to-many relationships.
4. **Report (PBIR)** — one page, 1280×720: title banner, 4 KPI cards, conversion-by-month column chart, page-value-band bar chart, visitor donut, traffic table (sorted by sessions), month slicer.
5. **Validate** — `pbir validate --all` (schema + field resolution + QA) and a Python validator that parses the TMDL/PBIR text directly: refs vs table files, measures vs DAX references, relationship endpoints, unbound fields, canvas bounds, visual overlaps.
6. **Cross-check** — pandas reproduces every measure from the raw rows; 40 tests pin the published totals.

---

## 📈 Key Results (verified run output)

### Headline KPIs (pandas = DAX measures)
| KPI | Value |
|---|---:|
| Sessions | 12,330 |
| Conversions | 1,908 |
| Conversion Rate | 15.47% |
| Avg Page Value | 5.89 |
| Avg Bounce Rate | 2.22% |
| Avg Exit Rate | 4.31% |
| Avg Session Minutes | 21.8 |
| Pages per Session | 34.6 |

### Conversion by month
| Month | Sessions | Conversions | Rate |
|---|---:|---:|---:|
| Nov | 2,998 | 760 | **25.4%** |
| Oct | 549 | 115 | 20.9% |
| Sep | 448 | 86 | 19.2% |
| Aug | 433 | 76 | 17.6% |
| Jul | 432 | 66 | 15.3% |
| Dec | 1,727 | 216 | 12.5% |
| May | 3,364 | 365 | 10.9% |
| Mar | 1,907 | 192 | 10.1% |
| Jun | 288 | 29 | 10.1% |
| Feb | 184 | 3 | **1.6%** |

### Page value bands
| Band | Sessions | Conversions | Rate |
|---|---:|---:|---:|
| 0 (no value) | 9,600 | 370 | 3.9% |
| 0-10 | 928 | 356 | 38.4% |
| 10-50 | 1,394 | 851 | 61.0% |
| 50-100 | 326 | 260 | 79.8% |
| 100+ | 82 | 71 | **86.6%** |

### Visitor types
| Visitor type | Sessions | Conversions | Rate |
|---|---:|---:|---:|
| New visitor | 1,694 | 422 | **24.9%** |
| Other | 85 | 16 | 18.8% |
| Returning visitor | 10,551 | 1,470 | 13.9% |

## 🔍 Key Findings

1. **Intent concentrates in a minority of sessions.** 22.1% of sessions have page value > 0 and carry 80.6% of all conversions. The zero band converts at 3.9% on 9,600 sessions; the 100+ band at 86.6% on 82.
2. **Seasonality dominates the month cut.** November converts at 25.4% (760/2,998), February at 1.6% (3/184) — a ~15× spread. Month Index sorting keeps the chart honest about order.
3. **New visitors convert at nearly twice the returning rate** (24.9% vs 13.9%), while returning visitors are 86% of traffic. The volume problem is re-engagement, not acquisition.
4. **Engagement is a gradient, not a threshold.** Conversion falls 27.2% → 2.2% across exit-rate quintiles and rises 4.7% → 25.4% across page-depth quintiles.
5. **Traffic sources differ in quality, not just size.** The busiest source (T2, 3,913 sessions) converts at 21.6%; T8 (343 sessions) converts at 27.7%.
6. **Weekends outperform weekdays** (17.4% vs 14.9%) on a fifth of the traffic.

## 💼 Business Recommendations

1. Use `Page Value Band` as the first filter in every review: a session that reached a value page is a different animal from one that did not.
2. Treat returning-visitor conversion as the core retention metric and investigate why it is half the new-visitor rate.
3. Plan campaign spend around the November peak and do not read February as a demand signal (184 sessions).
4. Do not rename the anonymised traffic codes in the dashboard; if the business maps them later, add the mapping to the TrafficType dimension in one place.
5. Extend the model with a date table at session-date grain once UCI provides exact dates (the extract only ships a month label).

## 🚀 Installation

```powershell
cd D:\Projects\Data_Analyst\06_Power_BI_Dashboards\25_Marketing_Analytics_Dashboard
python -m pip install --user -r requirements.txt
```

Optional (report authoring/validation CLI used to build the PBIR files):

```powershell
python -m pip install --user powerbi-report-builder   # provides `pbir`
```

## ▶️ Usage

```powershell
# Full pipeline: star schema -> measures -> charts + summary
python run_analysis.py

# Test suite (40 checks: dataset pins, TMDL structure, PBIR layout)
python -m pytest tests -q

# Structural validator for the PBIP artifacts (same checks the tests use)
python -m src.model_validator

# Notebook (already executed in-repo)
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/marketing_analysis.ipynb"

# Report gate (0 errors / 0 warnings expected)
pbir validate "MarketingAnalytics.Report" --all
```

## ✅ Validation

| Gate | Result |
|---|---|
| `pbir validate "MarketingAnalytics.Report" --all` | ✓ passed — 1 page, 10 visuals, 23 fields, 0 errors, 0 warnings |
| `python -m src.model_validator` | ✓ passed — 4 tables, 8 measures, 3 relationships, 10 visuals, 23 bindings |
| `python -m pytest tests -q` | ✓ **40 passed** |
| `python run_analysis.py` | ✓ complete — 8 charts, 5 processed files, 1 summary |
| Notebook execution | ✓ 27 cells, 14 code cells, 0 errors, 2 figures |

Pinned totals (any drift fails the suite): 12,330 sessions · 1,908 conversions · conversion rate 0.15474452554744525 · avg page value 5.889257862693593 · avg bounce 0.02219138047072182 · avg exit 0.04307279776650446 · pages/session 34.55020275750203 · 125 duplicate rows · valuable-session share 0.221411 → conversion share 0.806080.

## 📚 What I Learned

- **Profile for signal before building anything.** The first candidate dataset looked complete (200k rows, no nulls, a data dictionary) but every correlation was ~0; a 10-minute profile saved a whole fake dashboard. "Real-looking" is not "real".
- **`sortByColumn` is the right place for month ordering**: set once in TMDL, every visual sorts chronologically; doing it per-visual is duplicated work.
- **A single strong feature can restructure a dashboard.** Page value split 22/81, so the report leads with it instead of sessions.
- **Stay honest with anonymised codes.** Labelling TrafficType rows "Traffic source 2" is less pretty than "Paid Search" and more true.
- **PowerShell drops empty-string arguments** to native commands: `pbir add visual textbox … -t ""` silently shifted the remaining flags. Omitting `-t` fixed it.

## 📖 References

- [UCI: Online Shoppers Purchasing Intention Dataset](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset)
- [Hugging Face mirror used for download](https://huggingface.co/datasets/ScortonAI/online-shoppers-intention)
- [Power BI developer mode (PBIP/TMDL/PBIR)](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [Sort by column in Power BI / TMDL sortByColumn](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-sort-by-column)

---

*Project 25 of 50 · Data Analyst Portfolio · Category 06: Power BI Dashboards (4/5)*
