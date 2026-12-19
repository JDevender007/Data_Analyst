-- ============================================================
-- 05 · Promotions and attendance
-- ============================================================

-- 5.1 Promotion rate by department
SELECT d.name AS department,
       COUNT(DISTINCT e.employee_id) AS employees,
       COUNT(DISTINCT p.employee_id) AS promoted,
       ROUND(100.0 * COUNT(DISTINCT p.employee_id) / COUNT(DISTINCT e.employee_id), 1) AS promotion_pct
FROM employees e
JOIN departments d ON d.department_id = e.department_id
LEFT JOIN promotions p ON p.employee_id = e.employee_id
GROUP BY d.name
ORDER BY promotion_pct DESC;

-- 5.2 Days from hire to first promotion
SELECT ROUND(AVG(julianday(p.promotion_date) - julianday(e.hire_date)), 0) AS avg_days_to_promotion,
       COUNT(*) AS promotions
FROM promotions p
JOIN employees e ON e.employee_id = p.employee_id;

-- 5.3 Salary before vs after a promotion (closest salary rows around the date)
WITH before AS (
    SELECT p.promotion_id, p.employee_id, p.promotion_date,
           (SELECT MAX(salary) FROM salary_history s
            WHERE s.employee_id = p.employee_id AND s.effective_date <= p.promotion_date) AS salary_before
    FROM promotions p
),
after AS (
    SELECT b.promotion_id, b.employee_id, b.promotion_date, b.salary_before,
           (SELECT MIN(salary) FROM salary_history s
            WHERE s.employee_id = b.employee_id AND s.effective_date > b.promotion_date) AS salary_after
    FROM before b
)
SELECT COUNT(*) AS promotions_with_salary_rows,
       ROUND(AVG(salary_before), 0) AS avg_before,
       ROUND(AVG(salary_after), 0)  AS avg_after,
       ROUND(AVG(100.0 * (salary_after - salary_before) / salary_before), 1) AS avg_increase_pct
FROM after
WHERE salary_before IS NOT NULL AND salary_after IS NOT NULL;

-- 5.4 Attendance by department (2024)
SELECT d.name AS department,
       ROUND(AVG(a.days_absent), 2) AS avg_days_absent,
       SUM(a.days_absent)          AS total_days_absent
FROM attendance a
JOIN employees e   ON e.employee_id = a.employee_id
JOIN departments d ON d.department_id = e.department_id
WHERE a.month LIKE '2024-%'
GROUP BY d.name
ORDER BY avg_days_absent DESC;

-- 5.5 Monthly absence trend
SELECT month, ROUND(AVG(days_absent), 2) AS avg_days, SUM(days_absent) AS total_days
FROM attendance
GROUP BY month
ORDER BY month;
