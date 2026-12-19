-- 03_employee_ranking.sql
-- Top 10 employees by absence hours (matches the Excel Top-10 pivot).
SELECT
    employee_id,
    COUNT(*)                AS records,
    SUM(absence_hours)      AS hours,
    MAX(hit_target)         AS hit_target,
    MAX(disciplinary_failure) AS has_disciplinary
FROM absences
GROUP BY employee_id
ORDER BY hours DESC
LIMIT 10;
