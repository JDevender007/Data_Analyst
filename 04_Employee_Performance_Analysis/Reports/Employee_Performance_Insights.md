# Employee Attendance & Performance Insights Report

**Project:** 04_Employee_Performance_Analysis
**Data:** UCI Absenteeism at Work (ID 445) — 706 clean absence records, 36 employees, Brazilian courier company
**Tools:** Python (pandas) · Excel (PivotTables/PivotCharts/slicers) · SQL (DuckDB)

---

## 1. Executive Summary

Across 706 absence records, employees lost **5,043 hours**. The loss is overwhelmingly **medical**: 262 records account for **3,543 h (70.3%)**, averaging 13.5 h each, while administrative absences (368 records) are frequent but short (3.4 h average). Absence does **not** track the hit-target performance metric (r = 0.03), and all 40 disciplinary records carry zero recorded hours — the two HR signals are disconnected in this dataset.

Time patterns are clear: March (755 h) and July (730 h) are the heaviest months, Mondays the heaviest weekday (1,483 h), and Spring the heaviest season (1,624 h).

---

## 2. Method

1. **Cleaning** (`Python/01_clean_data.py`): trimmed headers, removed 34 exact duplicates (740 → 706), kept documented missing codes, mapped ICD reason groups / weekday / education from the official UCI documentation, derived season, age group, BMI class and hit-target band.
2. **Excel layer**: Raw_Data and Cleaned_Data tables, 10 PivotTables on one shared cache, 9 pivot charts, 3 slicers, 6 formula-driven KPI cards.
3. **Validation** (`SQL/*.sql` via `Scripts/run_sql_checks.py`): records, hours, averages, max, disciplinary count and hit-target average reproduced exactly with SQL; employee ranking and monthly pattern cross-checked against the pivots.

---

## 3. Findings

### 3.1 Where hours are lost (reason groups)

| Reason group | Records | Hours | Share | Avg h/record |
|---|---:|---:|---:|---:|
| Medical (ICD) | 262 | 3,543 | 70.3% | 13.5 |
| Administrative | 368 | 1,260 | 25.0% | 3.4 |
| Unjustified | 33 | 240 | 4.8% | 7.3 |
| Not specified | 43 | 0 | 0.0% | 0.0 |

Medical absences are long; administrative ones are many but short.

### 3.2 Employee concentration (top 10 by hours)

| Employee | Records | Hours | Hit target | Disciplinary |
|---|---:|---:|---:|---|
| 14 | 29 | 476 | 100 | No |
| 11 | 40 | 450 | 100 | Yes |
| 3 | 97 | 444 | 100 | Yes |
| 28 | 74 | 343 | 100 | Yes |
| 34 | 50 | 333 | 100 | No |
| 36 | 34 | 311 | 100 | Yes |
| 20 | 42 | 306 | 99 | Yes |
| 9 | 8 | 262 | 99 | No |
| 15 | 36 | 251 | 100 | Yes |
| 24 | 28 | 251 | 99 | Yes |

Employee 3 has the most absence *events* (97) but ranks third in hours; employee 14 has the most hours from far fewer events (29) — long absences vs frequent short ones are different problems.

### 3.3 Patterns

- **Month:** Mar 755 h · Jul 730 h · Apr 476 h · Nov 472 h … Jan 212 h
- **Weekday:** Monday 1,483 h · Tuesday 1,221 · Wednesday 1,081 · Friday 719 · Thursday 539
- **Season:** Spring 1,624 · Summer 1,429 · Autumn 1,107 · Winter 883
- **BMI class:** Overweight 1,910 h · Normal 1,712 · Obese 1,421 (record counts are similar, 225–254)

### 3.4 Performance signals

- Correlation between absence hours and hit target: **0.03** (no linear association).
- Disciplinary failure: 40 records; **all have 0 absence hours**. 21 of 36 employees have at least one.
- Social smokers: 351 h vs 4,692 h for non-smokers (smoking employees are very few, so this is anecdotal, not evidence).

---

## 4. Recommendations

| # | Recommendation | Evidence | Expected impact |
|---|---|---|---|
| 1 | Occupational-health programme and early medical follow-up | Medical = 70.3% of hours | reduces the dominant loss driver |
| 2 | Return-to-work plans for long absences | top 10 employees all exceed 250 h | shortens repeat long absences |
| 3 | Flexible scheduling for administrative absences | 368 short records | cuts lost hours without sanctions |
| 4 | Staffing plan for March/July peaks and Mondays | 755 h / 730 h months; 1,483 h Mondays | better coverage when absence is highest |
| 5 | Don't use discipline flags as an absence proxy | 0 h on all disciplinary records; r = 0.03 | avoids a wrong HR inference |

---

## 5. Limitations

- 36 employees, one company, one historical period — not generalisable.
- No department, salary or performance-rating fields; those roadmap topics are out of scope, not invented.
- The 740-record dataset is small; segment differences (BMI, smoker) rest on few records.
- Disciplinary records carrying zero hours suggests a recording convention, not zero real impact.

---

## 6. Reproducibility

```powershell
python Python\01_clean_data.py
python Scripts\run_sql_checks.py
```
