# Data Dictionary — HR Database

Database: `Database/hr.db` (SQLite) · Synthetic data (seed 42)

## departments (8)
department_id INTEGER PK · name TEXT UNIQUE · location TEXT

## jobs (5)
job_id INTEGER PK · title TEXT · level INTEGER (1–5, CHECK) · min_salary REAL · max_salary REAL (CHECK max > min)

## employees (200)
employee_id INTEGER PK · first_name · last_name · gender ('M'/'F', CHECK) · birth_date TEXT · hire_date TEXT · department_id FK → departments · job_id FK → jobs · manager_id FK → employees (self)

## salary_history (1,889)
salary_id INTEGER PK · employee_id FK · effective_date TEXT · salary REAL (CHECK > 0)

## promotions (47)
promotion_id INTEGER PK · employee_id FK · from_job_id FK → jobs · to_job_id FK → jobs · promotion_date TEXT

## attendance (4,800)
employee_id FK · month TEXT ('YYYY-MM') · days_absent INTEGER (CHECK 0–31) · PK(employee_id, month)

## Views
`vw_current_salary`: latest salary row per employee (ROW_NUMBER over effective_date).

## Portability notes
- `julianday()` is SQLite-specific → `DATEDIFF` (SQL Server) / date subtraction (PostgreSQL).
- Recursive CTE syntax is identical in SQL Server and PostgreSQL.
- `||` string concatenation → `CONCAT()` / `+` (SQL Server).
