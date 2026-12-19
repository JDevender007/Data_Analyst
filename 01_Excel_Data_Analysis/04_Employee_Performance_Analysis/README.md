<div align="center">

# 👥 Employee Performance Analysis

### HR attendance & performance analytics on 706 real absence records from 36 employees — absenteeism drivers, disciplinary flags, workload and hit-target context, delivered as an interactive Excel dashboard.

![Excel](https://img.shields.io/badge/Microsoft%20Excel-Dashboard-217346?style=for-the-badge&logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-DuckDB-4479A1?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 About

Employee Performance Analysis is Project 04 of my 50-project Data Analyst portfolio. It analyses the UCI **Absenteeism at Work** dataset (740 raw records from 36 employees of a Brazilian courier company) to understand where working hours are lost, which employees drive absenteeism, and how absence relates to performance signals such as hit target and disciplinary failure.

---

## 🎯 Business Problem

Absence is expensive but poorly understood. HR and operations managers cannot answer:

- Which absence reasons burn the most hours?
- Are a few employees responsible for most lost time?
- Do absences cluster in certain months, weekdays or seasons?
- Is absenteeism associated with lower performance (hit target) or disciplinary issues?

---

## 🎯 Objectives

- Clean and enrich the raw HR dataset with documented code mappings.
- Quantify lost hours by reason group, month, weekday, season and BMI class.
- Rank employees by absence hours.
- Compare absence levels with hit target and disciplinary records.
- Deliver an Excel dashboard with KPIs, charts and slicers.
- Validate every headline number with SQL.

## ❓ Business Questions

1. What is the total absence burden and average absence length?
2. Which reason groups (medical, administrative, unjustified) dominate?
3. Which employees accumulate the most absence hours?
4. When do absences peak (month, weekday, season)?
5. Is absence associated with hit-target performance or disciplinary action?

---

## 📊 Dataset Information

| Property | Value |
|---|---|
| Dataset | Absenteeism at Work |
| Source | UCI Machine Learning Repository, ID 445 |
| URL | https://archive.ics.uci.edu/dataset/445/absenteeism+at+work |
| Direct download | https://archive.ics.uci.edu/static/public/445/absenteeism+at+work.zip |
| Raw file | `Absenteeism_at_work.csv` (`;` separated) + attribute documentation |
| Raw records | 740 |
| Columns | 21 |
| Employees | 36 |
| License | CC BY 4.0 (UCI) |

### Data Dictionary (key columns)

| Column | Type | Description |
|---|---|---|
| ID | int | Employee identifier (1–36) |
| Reason for absence | int | ICD code 1–21, non-ICD 22–28, 0 = not specified |
| Month of absence | int | 1–12 (0 = missing) |
| Day of the week | int | 2 = Monday … 6 = Friday (per UCI doc) |
| Seasons | int | UCI season code |
| Transportation expense | int | Commuting cost |
| Distance from Residence to Work | int | km |
| Service time | int | Years of service |
| Age | int | Employee age |
| Work load Average/day | float | Workload metric |
| Hit target | int | Performance against target (81–100) |
| Disciplinary failure | int | 1 = yes |
| Education | int | 1 = high school … 4 = master/doctor |
| Body mass index | int | BMI |
| Absenteeism time in hours | int | Hours absent (target of the study) |

---

## 🛠 Technologies Used

- **Python** (pandas) — cleaning, enrichment, quality summary
- **SQL** (DuckDB dialect) — independent KPI validation
- **Microsoft Excel** — tables, PivotTables, PivotCharts, slicers, KPI dashboard

---

## ✨ Features

- Documented ICD reason mapping (21 medical groups + 7 non-medical categories)
- 34 exact duplicates removed, raw file untouched
- Excel workbook: Raw_Data, Cleaned_Data, PivotTables workspace (10 pivots, one shared cache), Dashboard
- Dashboard: 6 KPI cards, 9 charts, 3 slicers (Reason Group, Season, Disciplinary) filtering all pivots
- SQL validation of KPIs, reason groups, employee ranking and monthly pattern

---

## 📁 Folder Structure

```text
04_Employee_Performance_Analysis/
├── Dataset/
│   ├── absenteeism_at_work.zip
│   ├── Absenteeism_at_work.csv / .xls / .arff
│   ├── Attribute Information.docx
│   ├── cleaned_absenteeism.csv
│   └── data_quality_summary.txt
├── Excel/
│   └── Employee_Performance_Analysis.xlsx
├── Python/
│   └── 01_clean_data.py
├── SQL/
│   ├── 01_kpi_reconciliation.sql
│   ├── 02_absence_by_reason.sql
│   ├── 03_employee_ranking.sql
│   └── 04_monthly_pattern.sql
├── Scripts/
│   └── run_sql_checks.py
├── Screenshots/
│   └── 01..09_*.png
├── Reports/
└── README.md
```

---

## 🧹 Data Cleaning Process

1. Loaded the `;`-separated CSV and trimmed column names.
2. Removed **34 exact duplicate rows** → 706 records.
3. Kept documented zero codes as *missing* (43 unspecified reasons, 3 unknown months) instead of deleting them.
4. Mapped codes with the official UCI documentation: ICD reason groups, weekday names, education labels.
5. Derived analysis columns: reason group, season, age group, BMI class, hit-target band, disciplinary label.
6. Cross-checked the UCI season code against month-derived seasons (consistent).
7. Preserved the raw file; all changes live in `cleaned_absenteeism.csv`.

---

## 🔬 Analysis Methodology

- Descriptive KPIs over 706 records.
- Pivot-based segmentation by reason, month, weekday, season, BMI and education.
- Employee ranking by cumulative hours (Top-10 pivot filtered in Excel).
- Comparison of absence with hit target (correlation) and disciplinary flags.
- Independent SQL re-implementation of every headline metric.

| Check | Excel dashboard | SQL | Match |
|---|---|---|---|
| Absence records | 706 | 706 | ✅ |
| Total absence hours | 5,043 | 5,043 | ✅ |
| Avg hours / record | 7.14 | 7.14 | ✅ |
| Longest absence (h) | 120 | 120 | ✅ |
| Disciplinary cases | 40 | 40 | ✅ |
| Avg hit target | 94.5 | 94.5 | ✅ |

---

## 📈 KPIs

Total absence hours · absence records · average hours per record · longest absence · disciplinary cases · average hit target.

---

## 📊 Dashboard Features

- KPI strip (6 cards) driven by formulas over the cleaned table
- 9 charts: reason group, month (ranked), weekday, BMI class, top-10 employees, top-10 reasons, disciplinary split, season, education
- 3 slicers connected to all 10 PivotTables
- Consistent number formats and a documented PivotTables workspace

---

## 🔑 Key Findings

1. **Medical absences dominate lost time**: 262 records = 3,543 h (70.3% of all hours), averaging 13.5 h per record.
2. **Administrative absences are frequent but short**: 368 records, only 1,260 h (avg 3.4 h).
3. **Unjustified absences**: 33 records, 240 h.
4. **Employee concentration**: top employee (ID 14) = 476 h; the top 10 employees account for the majority of hours.
5. **Time pattern**: March (755 h) and July (730 h) are heaviest; January lightest (212 h). Mondays carry the most hours (1,483 h), Thursdays the least (539 h). Spring is the heaviest season (1,624 h).
6. **Absence is not associated with hit target** (r = 0.03) in this dataset.
7. **Data quirk:** all 40 disciplinary-failure records carry 0 absence hours, so the disciplinary flag cannot be linked to lost time here.
8. 21 of 36 employees have at least one disciplinary record.

---

## 💼 Business Recommendations

1. Prioritise occupational-health support: medical absences are 70% of lost hours.
2. Review long-absence cases (> 100 h) with HR for return-to-work plans.
3. Treat administrative absence (consultations, follow-ups) with scheduling flexibility rather than sanctions.
4. Investigate March/July workload peaks and Monday clustering when planning staffing.
5. Do not use the disciplinary flag as an absence proxy — the data shows the two are disconnected.

---

## 📸 Screenshots

All nine dashboard charts are in `Screenshots/` (exported directly from the workbook).

---

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\04_Employee_Performance_Analysis
python -m pip install --user pandas duckdb openpyxl
```

---

## ▶️ Execution

```powershell
# Re-download the data (once)
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/445/absenteeism+at+work.zip" -OutFile "Dataset\absenteeism_at_work.zip"
Expand-Archive -Path "Dataset\absenteeism_at_work.zip" -DestinationPath "Dataset"

# Clean + enrich
python Python\01_clean_data.py

# Validate with SQL
python Scripts\run_sql_checks.py
```

Open `Excel\Employee_Performance_Analysis.xlsx` and use the slicers on the Dashboard.

---

## 📋 Results

706 clean absence records fully reconciled between Excel and SQL; every dashboard KPI reproduces from the raw file with the documented pipeline.

---

## ⚠️ Limitations

- The dataset covers 36 employees of one company over a historical period; it is not representative of other organisations.
- No department, salary or rating fields exist in this dataset, so those roadmap topics are documented as out of scope rather than invented.
- Month labels are ranked in the dashboard (Excel pivot text-sorting), not chronological.
- The UCI season code has no published mapping; seasons here are derived from months and cross-checked against the code.
- 43 records have an unspecified reason and 3 an unknown month.

---

## 🚀 Future improvements

- Hierarchical/chronological month display with a date dimension.
- Add department and salary data if a richer HR dataset is chosen.
- Statistical test of weekday clustering (chi-square).
- Power BI version of the dashboard.

---

## 👨‍💻 Author

**Devender J**
Data Analyst • Python Developer • AI & Machine Learning Enthusiast

<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
