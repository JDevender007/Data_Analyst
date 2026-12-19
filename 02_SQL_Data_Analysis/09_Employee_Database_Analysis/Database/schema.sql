-- Employee database schema (SQLite; portable to SQL Server / PostgreSQL)
-- Synthetic data (fixed seed 42), clearly labelled in the README.

DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS promotions;
DROP TABLE IF EXISTS salary_history;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS jobs;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    name          TEXT NOT NULL UNIQUE,
    location      TEXT NOT NULL
);

CREATE TABLE jobs (
    job_id     INTEGER PRIMARY KEY,
    title      TEXT NOT NULL,
    level      INTEGER NOT NULL CHECK (level BETWEEN 1 AND 5),
    min_salary REAL NOT NULL,
    max_salary REAL NOT NULL,
    CHECK (max_salary > min_salary)
);

CREATE TABLE employees (
    employee_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    gender        TEXT CHECK (gender IN ('M', 'F')),
    birth_date    TEXT,
    hire_date     TEXT NOT NULL,
    department_id INTEGER NOT NULL REFERENCES departments(department_id),
    job_id        INTEGER NOT NULL REFERENCES jobs(job_id),
    manager_id    INTEGER REFERENCES employees(employee_id)
);

CREATE TABLE salary_history (
    salary_id      INTEGER PRIMARY KEY,
    employee_id    INTEGER NOT NULL REFERENCES employees(employee_id),
    effective_date TEXT NOT NULL,
    salary         REAL NOT NULL CHECK (salary > 0)
);

CREATE TABLE promotions (
    promotion_id  INTEGER PRIMARY KEY,
    employee_id   INTEGER NOT NULL REFERENCES employees(employee_id),
    from_job_id   INTEGER REFERENCES jobs(job_id),
    to_job_id     INTEGER REFERENCES jobs(job_id),
    promotion_date TEXT NOT NULL
);

CREATE TABLE attendance (
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    month       TEXT NOT NULL,
    days_absent INTEGER NOT NULL CHECK (days_absent BETWEEN 0 AND 31),
    PRIMARY KEY (employee_id, month)
);

CREATE INDEX idx_emp_department ON employees(department_id);
CREATE INDEX idx_emp_manager    ON employees(manager_id);
CREATE INDEX idx_salary_emp     ON salary_history(employee_id);
CREATE INDEX idx_promo_emp      ON promotions(employee_id);
CREATE INDEX idx_att_month      ON attendance(month);
