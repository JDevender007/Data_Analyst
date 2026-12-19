-- ============================================================
-- 01 · Schema overview and referential integrity
-- ============================================================

-- 1.1 Table inventory
SELECT 'departments' AS table_name, COUNT(*) AS rows FROM departments
UNION ALL SELECT 'jobs',        COUNT(*) FROM jobs
UNION ALL SELECT 'employees',   COUNT(*) FROM employees
UNION ALL SELECT 'salary_history', COUNT(*) FROM salary_history
UNION ALL SELECT 'promotions',  COUNT(*) FROM promotions
UNION ALL SELECT 'attendance',  COUNT(*) FROM attendance;

-- 1.2 Orphan checks (each must return 0)
SELECT 'employees->departments' AS fk, COUNT(*) AS orphans FROM employees e
    LEFT JOIN departments d ON d.department_id = e.department_id WHERE d.department_id IS NULL
UNION ALL
SELECT 'employees->jobs', COUNT(*) FROM employees e
    LEFT JOIN jobs j ON j.job_id = e.job_id WHERE j.job_id IS NULL
UNION ALL
SELECT 'employees->manager', COUNT(*) FROM employees e
    LEFT JOIN employees m ON m.employee_id = e.manager_id
    WHERE e.manager_id IS NOT NULL AND m.employee_id IS NULL
UNION ALL
SELECT 'salary->employees', COUNT(*) FROM salary_history s
    LEFT JOIN employees e ON e.employee_id = s.employee_id WHERE e.employee_id IS NULL
UNION ALL
SELECT 'attendance->employees', COUNT(*) FROM attendance a
    LEFT JOIN employees e ON e.employee_id = a.employee_id WHERE e.employee_id IS NULL;
