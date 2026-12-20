<div align="center">

# 📊 HR Analytics Dashboard (Power BI)

### A hand-authored Power BI project in developer mode (PBIP) on the IBM HR Employee Attrition extract — TMDL semantic model (Employee grain + Department/Job Role dimensions, 8 DAX measures) and a one-page PBIR workforce report with 10 visuals, all plain-text and validated without Power BI Desktop.

![Power BI](https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20TMDL%20%C2%B7%20PBIR-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-19%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 23 of the 50-project portfolio (second project of the Power BI category). HR leadership needs one trustworthy view of workforce attrition: who is leaving, where it concentrates, what separates leavers from stayers, and which levers (overtime, pay, tenure) actually carry the signal. The deliverable is not a chart — it is a **Power BI project in developer mode**: `HRAnalytics.pbip` opens in Power BI Desktop, but every artifact (semantic model in **TMDL**, report in **PBIR**) is plain text, so the whole model and report are version-controlled, diffable and testable in CI — no `.pbix` binary anywhere.

## 🎯 Business Problem

- Attrition reporting lived in one-off HR spreadsheets with no shared definition of "attrition rate" or "headcount".
- Analysts could not answer "where is attrition concentrating?" without rebuilding pivots per department.
- The three constant columns (`EmployeeCount`, `Over18`, `StandardHours`) cluttered every extract and hid the real fields.
- Model correctness had to be verifiable without opening Power BI Desktop.

## 🎯 Objectives

- Load the IBM HR attrition extract through an M parameter (`DataPath`) so the model is portable and refreshable.
- Build a dimensional semantic model: Employee grain table + Department and Job Role dimensions, 2 relationships, 8 DAX measures (constant columns dropped in M, documented).
- Author a single-page workforce report: 4 KPI cards, department and job-role attrition bars, department detail table, job-family donut, department slicer.
- Validate everything (TMDL structure, PBIR bindings, canvas layout, data totals) with 19 pytest checks and `pbir validate --all`.

## ❓ Business Questions

1. What is our headcount and overall attrition rate — and how does it split by department?
2. Which job roles carry disproportionate attrition risk?
3. What separates leavers from stayers: pay, tenure, overtime or survey scores?
4. Can HR slice the story by department themselves?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/ibm_hr_attrition.csv` |
| Source | IBM HR Analytics Employee Attrition (public teaching dataset) |
| Grain | One row per employee — **1,470 rows × 35 columns** |
| Outcome | **237 leavers = 16.12% attrition** · 1,233 stayers |
| Coverage | 3 departments (961 R&D · 446 Sales · 63 HR) · 9 job roles · 6 education fields |
| Means | Monthly income **$6,503** · age 36.9 · tenure 7.0 yrs · job satisfaction 2.72/5 |

Data-quality handling (documented, not hidden):
- Zero nulls, zero duplicate `EmployeeNumber` keys — verified in tests.
- `EmployeeCount`, `Over18`, `StandardHours` are constant in every row (1 / "Y" / 80) and carry no signal; the model's M query drops them (`Table.RemoveColumns`) and the test suite pins that they never reappear as model columns.
- Source headers (`MonthlyIncome`, `YearsAtCompany`, …) are renamed in M to report-friendly names (`Monthly Income`, `Years At Company`, …); the pandas loader keeps the raw names and is the ground truth for every measure.

## 🛠 Technologies

Power BI Developer Mode (PBIP) · TMDL · PBIR · `pbir` CLI · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
23_HR_Analytics_Dashboard/
├── Dataset/raw/ibm_hr_attrition.csv     # 1,470 employees (IBM HR extract)
├── HRAnalytics.pbip                     # Power BI project entry point
├── HRAnalytics.SemanticModel/           # TMDL model (plain text)
│   └── definition/
│       ├── model.tmdl                   # refs, culture, data-access options
│       ├── database.tmdl                # compatibilityLevel 1550
│       ├── relationships.tmdl           # 2 relationships (GUID-named)
│       ├── expressions.tmdl             # DataPath M parameter
│       └── tables/                      # Employee (32 cols + 8 measures), Department, JobRole
├── HRAnalytics.Report/                  # PBIR report (plain text)
│   └── definition/pages/3b7f…/          # "HR Dashboard": 10 visuals
├── src/
│   ├── data_loader.py                   # CSV load + typing + cardinality snapshot
│   ├── analysis.py                      # KPIs, attrition cuts, leaver profile, overtime impact
│   ├── model_validator.py               # TMDL + PBIR parser and structural validator
│   └── visualization.py                 # layout preview, model diagram, attrition charts
├── notebooks/project23_notebook.ipynb   # (executed)
├── outputs/charts/                      # dashboard_layout, semantic_model_erd, attrition_by_department,
│                                        # attrition_by_jobrole, income_leavers_vs_stayers
├── outputs/processed_data/              # attrition_by_department, attrition_by_jobrole,
│                                        # attrition_by_overtime, leaver_profile, kpis.json
├── outputs/reports/analysis_summary.md
├── tests/test_project.py                # 19 tests (data + TMDL + PBIR layers)
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Acquire** — mirror the IBM HR Employee Attrition CSV into `Dataset/raw/` so the repo is self-contained.
2. **Model (TMDL)** — `Employee` grain (32 columns after dropping 3 constants, 8 measures) with an M partition reading the in-repo CSV via `Csv.Document(File.Contents(DataPath))`; `Department` (name + code) and `Job Role` (role + Job Family taxonomy + Role Level) dimensions derived in M from the same file; 2 one-to-many relationships; 8 measures (`Headcount`, `Attrition Count`, `Attrition Rate`, `Avg Monthly Income`, `Avg Age`, `Avg Tenure`, `Overtime Share`, `Avg Job Satisfaction`).
3. **Report (PBIR)** — one page, 1280×720: title banner, 4 KPI cards, department attrition bar, job-role attrition bar, department detail table, job-family donut, department slicer. Every field binding written as `role:Table.Field` and checked against the model.
4. **Validate** — `pbir validate --all` (schema + field resolution + QA) and a Python validator that parses the TMDL/PBIR text directly: refs vs table files, partitions, relationship endpoints, unbound fields, canvas bounds, visual overlaps.
5. **Cross-check** — pandas reproduces every measure from the raw rows; 19 tests pin the published totals (1,470 rows, 237 leavers, 16.12% attrition, 961/446/63 departments).

---

## 📈 Key Results (verified run output)

### Headline KPIs (pandas = DAX measures)
| KPI | Value |
|---|---:|
| Headcount | 1,470 |
| Attrition Count | 237 |
| Attrition Rate | 16.12% |
| Avg Monthly Income | $6,503 |
| Avg Tenure | 7.0 yrs |
| Overtime Share | 28.3% |

### Attrition cuts
| Cut | Highest | Lowest |
|---|---|---|
| Department | Sales 20.6% (92/446) | R&D 13.8% (133/961) |
| Job role | Sales Representative 39.8% (33/83) | Research Director 2.5% (2/80) |
| Overtime | Yes 30.5% (127/416) | No 10.4% (110/1,054) |
| Marital status | Single 25.5% | Divorced 10.1% |

## 🔑 Key Findings

1. **Overall attrition is 16.1%** (237 of 1,470) — but the department average hides the concentration: Sales Reps leave at 39.8% and Laboratory Technicians at 23.9%.
2. **Overtime is the strongest single separator**: 30.5% of overtime workers left vs 10.4% of non-overtime workers — a 2.9× gap.
3. **Leavers earn less and leave sooner**: $4,787 vs $6,833 monthly income, 5.1 vs 7.4 years tenure, younger (33.6 vs 37.6).
4. **Survey scores dip only mildly** (job satisfaction 2.47 vs 2.78) — pay, tenure and overtime hours carry the signal, not the engagement survey alone.
5. **Seniority protects**: Managers (4.9%) and Research Directors (2.5%) barely lose anyone.

## 💼 Business Recommendations

1. Open `HRAnalytics.pbip` in Power BI Desktop for the live dashboard; use the department slicer in reviews.
2. Treat overtime as a retention lever: review the 416 overtime employees, starting with Sales and Lab Techs.
3. Investigate the Sales Representative band — 39.8% attrition on 83 heads is the sharpest single risk.
4. Revisit pay positioning for the lower income quartile of leavers (median $3,202 vs $5,204 for stayers).
5. Extend the model (hire-date dimension, compensation bands) before adding more pages.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\06_Power_BI_Dashboards\23_HR_Analytics_Dashboard
python -m pip install --user -r requirements.txt
```

Optional (report authoring/validation CLI used to build the PBIR files):

```powershell
python -m pip install --user pbir
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/project23_notebook.ipynb"
pbir validate "HRAnalytics.Report" --all     # optional: official report validation
```

Open `HRAnalytics.pbip` in Power BI Desktop (requires Power BI Desktop with developer-mode PBIP support).

## 📋 Results

- **19 tests pass** across three layers: dataset totals/cardinality (1,470 / 237 / 16.12% / 961-446-63, constants constant), TMDL structure (tabs, partitions, measure DAX + format strings, relationship endpoints, `DataPath` usage, dropped constants), and PBIR (schemas, theme file, layout bounds, zero overlaps, all 15 bindings resolve to model fields).
- `pbir validate --all` → **valid, 0 errors, 0 warnings** (10 visuals, 23 field references checked).
- Notebook executes end-to-end (16 code cells, 0 errors).
- Charts: `dashboard_layout.png` (report footprint), `semantic_model_erd.png`, `attrition_by_department.png`, `attrition_by_jobrole.png`, `income_leavers_vs_stayers.png`.

## ⚠️ Limitations

- The IBM HR extract is a teaching dataset with no hire/termination dates — attrition is a snapshot outcome, so no tenure-cohort or time-trend analysis is possible from this file alone.
- `Attrition` is recorded as Yes/No without reason codes; the model explains *where* risk concentrates, not *why* any individual left.
- The Python validator parses TMDL text with a purpose-built parser — it catches structural regressions but is not a full TMDL grammar (the official check is `pbir validate` / opening in Power BI Desktop).
- Power BI Desktop is required to *render* the report; this repo proves structure and data correctness, not pixel output.

## 🚀 Future Improvements

- Add a hire-date/termination-date table once available and move to time-based attrition measures (rolling 12-month rate).
- Add compensation bands and a pay-equity cut (income percentile vs attrition).
- Second page with drill-through by job role + bookmarks for exec vs HR-partner views.
- Publish to Fabric via `pbir deploy` and schedule model refresh.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
