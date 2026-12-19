-- 04_monthly_pattern.sql
-- Absence hours per month label, ranked (matches the ranked month chart).
SELECT
    month,
    COUNT(*)           AS records,
    SUM(absence_hours) AS hours
FROM absences
GROUP BY month
ORDER BY hours DESC;
