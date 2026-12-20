# HR Analytics Dashboard - Analysis Summary

## 1. Dataset

- Source: IBM HR Employee Attrition extract (1,470 employees x 35 columns), mirrored to CSV in `Dataset/raw/`.
- Grain: one row per employee; 1,470 distinct employee numbers, 3 departments, 9 job roles.
- Outcome: 237 recorded leavers = 16.12% attrition.
- Constant columns (`EmployeeCount`, `Over18`, `StandardHours`) carry no signal and are dropped in the model's M query.

## 2. Headline KPIs (pandas equivalents of the model measures)

- Headcount: **1,470**  |  Attrition Count: **237**   |  Attrition Rate: **16.12%**
- Avg Monthly Income: **$6,503**  |  Avg Tenure: **7.0 yrs**  |  Avg Age: 36.9
- Overtime Share: 28.3%  |  Avg Job Satisfaction: 2.73 / 5

## 3. Findings

- Sales carries the highest departmental attrition (20.6%, 92/446) vs 13.8% in Research & Development - but the role cut shows the concentration is inside Sales: Sales Representative leaves at 39.8% (33/83), while Research Director loses only 2.5%.
- Overtime is the strongest single separator: 30.5% of overtime workers left (127/416) vs 10.4% of non-overtime workers - a 2.9x gap.
- Leavers are paid and retained less: $4,787 average monthly income vs $6,833 for stayers, and 5.1 vs 7.4 years of tenure (leavers are also younger: 33.6 vs 37.6).
- Engagement dips but does not collapse: job satisfaction 2.47 vs 2.78 - the pay/tenure/overtime gaps carry the signal, not survey scores alone.

## 4. Semantic model (TMDL) validation

| Table | Columns | Measures | Partition |
|---|---|---|---|
| Employee | 32 | 8 | yes |
| Department | 2 | 0 | yes |
| JobRole | 3 | 0 | yes |

- Relationships: 2 (Employee -> Department, Employee -> Job Role).
- Model refs match table files: yes (3 tables).

### Measures defined in the model

| Measure | DAX | Format | Table |
|---|---|---|---|
| Headcount | `COUNTROWS ( Employee )` | `#,0` | Employee
| Attrition Count | `COUNTIFS ( Employee[Attrition], "Yes" )` | `#,0` | Employee
| Attrition Rate | `DIVIDE ( [Attrition Count], [Headcount] )` | `0.0%` | Employee
| Avg Monthly Income | `AVERAGE ( Employee[Monthly Income] )` | `$#,0` | Employee
| Avg Age | `AVERAGE ( Employee[Age] )` | `0.0` | Employee
| Avg Tenure | `AVERAGE ( Employee[Years At Company] )` | `0.0` | Employee
| Overtime Share | `DIVIDE ( COUNTIFS ( Employee[Overtime], "Yes" ), [Headcount] )` | `0.0%` | Employee
| Avg Job Satisfaction | `AVERAGE ( Employee[Job Satisfaction] )` | `0.0` | Employee

## 5. Report (PBIR) validation

- Page: **HR Dashboard**, 10 visuals, 15 field bindings - all resolve to model fields (cross-checked in Python and by `pbir validate --all`).
- Layout: title banner + 4 KPI cards (Headcount / Attrition Rate / Avg Income / Avg Tenure), department and job-role attrition bars, department detail table, job-family donut, department slicer; nothing outside the 1280x720 canvas and no overlapping visuals.

## 6. Deliverables

- `outputs\charts\dashboard_layout.png` - report layout preview.
- `outputs\charts\semantic_model_erd.png` - model diagram.
- `outputs\charts\attrition_by_department.png` - attrition by department.
- `outputs\charts\attrition_by_jobrole.png` - attrition by job role.
- `outputs\charts\income_leavers_vs_stayers.png` - income: leavers vs stayers.
- `HRAnalytics.pbip` - open in Power BI Desktop (developer mode).
