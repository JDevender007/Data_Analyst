-- ============================================================
-- 02 · Employee analysis: headcount, demographics, tenure
-- ============================================================

-- 2.1 Headcount by department (with share)
SELECT d.name AS department, d.location,
       COUNT(*) AS employees,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM employees e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name, d.location
ORDER BY employees DESC;

-- 2.2 Gender split
SELECT gender, COUNT(*) AS employees,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM employees), 1) AS pct
FROM employees
GROUP BY gender;

-- 2.3 Tenure bands (as of 2024-12-31)
SELECT CASE
           WHEN (julianday('2024-12-31') - julianday(hire_date)) / 365 < 2  THEN '< 2 years'
           WHEN (julianday('2024-12-31') - julianday(hire_date)) / 365 < 5  THEN '2-5 years'
           WHEN (julianday('2024-12-31') - julianday(hire_date)) / 365 < 10 THEN '5-10 years'
           ELSE '10+ years'
       END AS tenure_band,
       COUNT(*) AS employees
FROM employees
GROUP BY tenure_band
ORDER BY MIN(julianday('2024-12-31') - julianday(hire_date));

-- 2.4 Age bands
SELECT CASE
           WHEN (julianday('2024-12-31') - julianday(birth_date)) / 365 < 30 THEN '< 30'
           WHEN (julianday('2024-12-31') - julianday(birth_date)) / 365 < 40 THEN '30-39'
           WHEN (julianday('2024-12-31') - julianday(birth_date)) / 365 < 50 THEN '40-49'
           ELSE '50+'
       END AS age_band,
       COUNT(*) AS employees
FROM employees
GROUP BY age_band
ORDER BY age_band;

-- 2.5 Department demographics (gender split + avg tenure)
SELECT d.name AS department,
       SUM(CASE WHEN e.gender = 'M' THEN 1 ELSE 0 END) AS men,
       SUM(CASE WHEN e.gender = 'F' THEN 1 ELSE 0 END) AS women,
       ROUND(AVG((julianday('2024-12-31') - julianday(e.hire_date)) / 365.0), 1) AS avg_tenure_years
FROM employees e
JOIN departments d ON d.department_id = e.department_id
GROUP BY d.name
ORDER BY avg_tenure_years DESC;
