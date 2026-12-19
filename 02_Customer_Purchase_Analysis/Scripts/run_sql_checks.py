"""Run the project's SQL checks against the raw dataset with DuckDB.

Usage (from the project root):
    python Scripts/run_sql_checks.py

Loads Dataset/shopping_trends.csv into an in-memory DuckDB view named
`shopping_trends`, then executes every SQL/*.sql file in order and prints
each result set. No database server and no dependencies beyond duckdb/pandas.
"""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "Dataset" / "shopping_trends.csv"
SQL_DIR = ROOT / "SQL"


def statements(text: str):
    """Split a .sql file into statements, ignoring comments and blank pieces."""
    clean = "\n".join(line for line in text.splitlines() if not line.strip().startswith("--"))
    for stmt in clean.split(";"):
        if stmt.strip():
            yield stmt.strip()


def main() -> None:
    if not CSV.exists():
        raise SystemExit(f"Dataset not found: {CSV}")

    con = duckdb.connect()
    csv_sql = str(CSV).replace("\\", "/").replace("'", "''")
    con.execute(
        f"CREATE VIEW shopping_trends AS SELECT * FROM read_csv_auto('{csv_sql}', header=true)"
    )

    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        print(f"\n{'=' * 78}\n{sql_file.name}\n{'=' * 78}")
        for i, stmt in enumerate(statements(sql_file.read_text(encoding="utf-8")), start=1):
            result = con.execute(stmt).df()
            print(f"\n-- statement {i}")
            print(result.to_string(index=False) if not result.empty else "(no rows)")

    con.close()


if __name__ == "__main__":
    main()
