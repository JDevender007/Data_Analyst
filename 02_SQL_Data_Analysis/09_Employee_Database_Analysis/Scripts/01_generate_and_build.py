"""Project 09 - generate a realistic synthetic HR dataset and build the database.

WHY SYNTHETIC: employee salary/department/promotion data is privacy-sensitive and
no suitable public dataset exists. The data is generated with a FIXED SEED (42) so
every run reproduces exactly the same database, and it is clearly labelled
synthetic in the README.

Outputs: Dataset/*.csv and Database/hr.db
Run: python Scripts/01_generate_and_build.py
"""
from pathlib import Path
import random
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"
DB = ROOT / "Database" / "hr.db"
SCHEMA = ROOT / "Database" / "schema.sql"

random.seed(42)
N_EMPLOYEES = 200

DEPARTMENTS = [
    ("Sales", "Mumbai"), ("Marketing", "Mumbai"), ("Finance", "Delhi"),
    ("Engineering", "Bengaluru"), ("Operations", "Chennai"), ("HR", "Delhi"),
    ("Support", "Bengaluru"), ("Analytics", "Mumbai"),
]
JOBS = [
    # title, level, min_salary, max_salary
    ("Analyst", 1, 480000, 700000),
    ("Senior Analyst", 2, 700000, 1000000),
    ("Manager", 3, 1000000, 1500000),
    ("Senior Manager", 4, 1500000, 2200000),
    ("Director", 5, 2200000, 3200000),
]
FIRST = ["Aarav", "Priya", "Rohan", "Sneha", "Vikram", "Ananya", "Karan", "Meera", "Arjun", "Divya",
         "Rahul", "Ishita", "Sameer", "Neha", "Aditya", "Kavya", "Nikhil", "Pooja", "Sanjay", "Tara"]
LAST = ["Sharma", "Patel", "Kumar", "Singh", "Iyer", "Reddy", "Gupta", "Nair", "Mehta", "Rao"]


def main() -> None:
    DATA.mkdir(exist_ok=True)

    depts = pd.DataFrame(DEPARTMENTS, columns=["name", "location"])
    depts.insert(0, "department_id", range(1, len(depts) + 1))
    jobs = pd.DataFrame(JOBS, columns=["title", "level", "min_salary", "max_salary"])
    jobs.insert(0, "job_id", range(1, len(jobs) + 1))

    employees = []
    for eid in range(1, N_EMPLOYEES + 1):
        dept = random.randint(1, len(depts))
        job = random.randint(1, len(jobs))
        hire = pd.Timestamp("2008-01-01") + pd.Timedelta(days=random.randint(0, 16 * 365))
        manager = None
        if eid > 20:
            manager = random.randint(1, eid - 1)
        employees.append({
            "employee_id": eid,
            "first_name": random.choice(FIRST),
            "last_name": random.choice(LAST),
            "gender": random.choice(["M", "F"]),
            "birth_date": (pd.Timestamp("1975-01-01") + pd.Timedelta(days=random.randint(0, 25 * 365))).date().isoformat(),
            "hire_date": hire.date().isoformat(),
            "department_id": dept,
            "job_id": job,
            "manager_id": manager,
        })
    emp = pd.DataFrame(employees)

    # salary history: start at job band, then yearly adjustments
    salaries, sid = [], 1
    for _, e in emp.iterrows():
        j = jobs[jobs.job_id == e.job_id].iloc[0]
        base = random.uniform(j.min_salary, j.max_salary)
        start = pd.Timestamp(e.hire_date)
        current = base
        while start < pd.Timestamp("2024-12-31"):
            salaries.append({"salary_id": sid, "employee_id": e.employee_id,
                             "effective_date": start.date().isoformat(), "salary": round(current, 2)})
            sid += 1
            start += pd.Timedelta(days=365)
            current *= random.uniform(1.02, 1.09)
    sal = pd.DataFrame(salaries)

    # promotions: ~35% of employees, moving one level up
    promos, pid = [], 1
    for _, e in emp.iterrows():
        if random.random() < 0.35:
            j = jobs[jobs.job_id == e.job_id].iloc[0]
            higher = jobs[jobs.level == min(j.level + 1, 5)]
            if len(higher):
                pdate = pd.Timestamp(e.hire_date) + pd.Timedelta(days=random.randint(365, 2000))
                if pdate < pd.Timestamp("2024-12-31"):
                    promos.append({"promotion_id": pid, "employee_id": e.employee_id,
                                   "from_job_id": e.job_id, "to_job_id": int(higher.iloc[0].job_id),
                                   "promotion_date": pdate.date().isoformat()})
                    pid += 1
    promo = pd.DataFrame(promos)

    # attendance: monthly days absent
    att = []
    for eid in emp.employee_id:
        for month in pd.period_range("2023-01", "2024-12", freq="M"):
            att.append({"employee_id": eid, "month": str(month),
                        "days_absent": random.choices([0, 1, 2, 3, 5, 8], weights=[45, 25, 13, 8, 6, 3])[0]})
    attend = pd.DataFrame(att)

    depts.to_csv(DATA / "departments.csv", index=False)
    jobs.to_csv(DATA / "jobs.csv", index=False)
    emp.to_csv(DATA / "employees.csv", index=False)
    sal.to_csv(DATA / "salary_history.csv", index=False)
    promo.to_csv(DATA / "promotions.csv", index=False)
    attend.to_csv(DATA / "attendance.csv", index=False)
    print(f"generated: {len(emp)} employees, {len(sal):,} salary rows, {len(promo)} promotions, {len(attend):,} attendance rows")

    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    try:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        for name in ("departments", "jobs", "employees", "salary_history", "promotions", "attendance"):
            pd.read_csv(DATA / f"{name}.csv").to_sql(name, con, if_exists="append", index=False)
        con.commit()
        for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"{t:15} {n:>7,}")
        print("integrity:", con.execute("PRAGMA integrity_check").fetchone()[0])
        orphans = con.execute("SELECT COUNT(*) FROM employees e LEFT JOIN departments d ON d.department_id=e.department_id WHERE d.department_id IS NULL").fetchone()[0]
        print("employees without department (should be 0):", orphans)
    finally:
        con.close()
    print(f"database ready: {DB}")


if __name__ == "__main__":
    main()
