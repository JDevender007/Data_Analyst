-- 01_kpi_reconciliation.sql
-- Headline KPIs for the Excel dashboard, recomputed from the cleaned data.
-- Expected: records = 706 | hours = 5,043 | avg = 7.14 | max = 120 | disciplinary = 40 | avg hit target = 94.5
SELECT
    COUNT(*)                                   AS records,
    SUM(absence_hours)                         AS total_absence_hours,
    ROUND(AVG(absence_hours), 2)                AS avg_hours_per_record,
    MAX(absence_hours)                         AS longest_absence_hours,
    SUM(disciplinary_failure)                  AS disciplinary_cases,
    ROUND(AVG(hit_target), 1)                   AS avg_hit_target
FROM absences;
