"""Run Project 03's SQL checks against the cleaned transactions with DuckDB.

Usage (from the project root):
    python Scripts/run_sql_checks.py

Loads Dataset/cleaned_transactions.csv as the `transactions` view and
executes every SQL/*.sql file, printing each result set.
"""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "Dataset" / "cleaned_transactions.csv"
SQL_DIR = ROOT / "SQL"


def statements(text: str):
    clean = "\n".join(line for line in text.splitlines() if not line.strip().startswith("--"))
    for stmt in clean.split(";"):
        if stmt.strip():
            yield stmt.strip()


def main() -> None:
    if not CSV.exists():
        raise SystemExit(f"cleaned transactions not found: {CSV} (run Python/01_clean_transactions.py first)")

    con = duckdb.connect()
    csv_sql = str(CSV).replace("\\", "/").replace("'", "''")
    con.execute(f"CREATE VIEW transactions AS SELECT * FROM read_csv_auto('{csv_sql}', header=true)")

    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        print(f"\n{'=' * 70}\n{sql_file.name}\n{'=' * 70}")
        for i, stmt in enumerate(statements(sql_file.read_text(encoding="utf-8")), start=1):
            result = con.execute(stmt).df()
            print(f"\n-- statement {i}")
            print(result.to_string(index=False) if not result.empty else "(no rows)")
    con.close()


if __name__ == "__main__":
    main()
