-- ============================================================
-- 04 · Organisation hierarchy (self-join)
-- ============================================================

-- 4.1 Employee -> manager pairs
SELECT e.employee_id, e.first_name || ' ' || e.last_name AS employee,
       m.employee_id AS manager_id,
       COALESCE(m.first_name || ' ' || m.last_name, '(none)') AS manager
FROM employees e
LEFT JOIN employees m ON m.employee_id = e.manager_id
ORDER BY e.employee_id
LIMIT 15;

-- 4.2 Span of control: managers with most direct reports
SELECT m.employee_id, m.first_name || ' ' || m.last_name AS manager,
       d.name AS department, COUNT(*) AS direct_reports
FROM employees e
JOIN employees m  ON m.employee_id = e.manager_id
JOIN departments d ON d.department_id = m.department_id
GROUP BY m.employee_id, manager, d.name
ORDER BY direct_reports DESC
LIMIT 10;

-- 4.3 Employees without a manager
SELECT COUNT(*) AS without_manager FROM employees WHERE manager_id IS NULL;

-- 4.4 Recursive org chain for one employee (CTE)
WITH RECURSIVE chain(employee_id, name, manager_id, depth) AS (
    SELECT employee_id, first_name || ' ' || last_name, manager_id, 0
    FROM employees WHERE employee_id = 5
    UNION ALL
    SELECT m.employee_id, m.first_name || ' ' || m.last_name, m.manager_id, chain.depth + 1
    FROM employees m JOIN chain ON m.employee_id = chain.manager_id
)
SELECT depth, employee_id, name FROM chain ORDER BY depth;
