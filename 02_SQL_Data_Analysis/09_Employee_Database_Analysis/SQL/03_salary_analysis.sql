-- ============================================================
-- 03 · Salary analysis (latest salary per employee)
-- ============================================================

-- 3.1 Current salary per employee (ROW_NUMBER on salary history)
DROP VIEW IF EXISTS vw_current_salary;
CREATE VIEW vw_current_salary AS
SELECT ranked.employee_id, ranked.salary, ranked.effective_date
FROM (
    SELECT employee_id, salary, effective_date,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY effective_date DESC) AS rn
    FROM salary_history
) ranked
WHERE rn = 1;

-- 3.2 Salary by job level and department
SELECT j.level, j.title,
       COUNT(*) AS employees,
       ROUND(MIN(s.salary), 0) AS min_salary,
       ROUND(AVG(s.salary), 0) AS avg_salary,
       ROUND(MAX(s.salary), 0) AS max_salary
FROM vw_current_salary s
JOIN employees e ON e.employee_id = s.employee_id
JOIN jobs j      ON j.job_id = e.job_id
GROUP BY j.level, j.title
ORDER BY j.level;

-- 3.3 Department payroll
SELECT d.name AS department,
       COUNT(*) AS employees,
       ROUND(SUM(s.salary), 0) AS payroll,
       ROUND(AVG(s.salary), 0) AS avg_salary
FROM vw_current_salary s
JOIN employees e  ON e.employee_id = s.employee_id
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY payroll DESC;

-- 3.4 Salary percentiles (NTILE / PERCENT_RANK)
WITH p AS (
    SELECT salary,
           NTILE(4) OVER (ORDER BY salary) AS quartile,
           ROUND(PERCENT_RANK() OVER (ORDER BY salary), 2) AS pct_rank
    FROM vw_current_salary
)
SELECT quartile, COUNT(*) AS employees,
       ROUND(MIN(salary), 0) AS min_salary, ROUND(MAX(salary), 0) AS max_salary
FROM p
GROUP BY quartile
ORDER BY quartile;

-- 3.5 Band compliance: is anyone outside their job's salary band?
SELECT e.employee_id, j.title, ROUND(s.salary, 0) AS salary,
       j.min_salary, j.max_salary,
       CASE WHEN s.salary < j.min_salary THEN 'below band'
            WHEN s.salary > j.max_salary THEN 'above band'
            ELSE 'in band' END AS band_status
FROM vw_current_salary s
JOIN employees e ON e.employee_id = s.employee_id
JOIN jobs j      ON j.job_id = e.job_id
WHERE s.salary < j.min_salary OR s.salary > j.max_salary
ORDER BY band_status, salary DESC
LIMIT 20;
