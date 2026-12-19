-- 02_absence_by_reason.sql
-- Which reason groups drive lost hours? (Medical vs Administrative vs Unjustified)
SELECT
    reason_group,
    COUNT(*)                      AS records,
    SUM(absence_hours)            AS hours,
    ROUND(AVG(absence_hours), 1)   AS avg_hours,
    ROUND(100.0 * SUM(absence_hours) / SUM(SUM(absence_hours)) OVER (), 1) AS pct_of_hours
FROM absences
GROUP BY reason_group
ORDER BY hours DESC;
