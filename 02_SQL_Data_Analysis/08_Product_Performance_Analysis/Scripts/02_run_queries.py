"""Project 08 - run every SQL file against the product performance database.

Usage (from the project root, after Scripts/01_build_database.py):
    python Scripts/02_run_queries.py            # all files
    python Scripts/02_run_queries.py 05         # only files starting with 05

Prints each result set as a table.
"""
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "Database" / "products.db"
SQL_DIR = ROOT / "SQL"


def statements(text: str):
    clean = "\n".join(line for line in text.splitlines() if not line.strip().startswith("--"))
    for stmt in clean.split(";"):
        if stmt.strip():
            yield stmt.strip()


def print_table(cur) -> None:
    rows = cur.fetchall()
    if not rows:
        print("(no rows)")
        return
    headers = [d[0] for d in cur.description]
    widths = [len(h) for h in headers]
    str_rows = []
    for row in rows:
        cells = ["" if v is None else str(v) for v in row]
        str_rows.append(cells)
        for i, c in enumerate(cells):
            widths[i] = max(widths[i], len(c))
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("-" * len(line))
    for cells in str_rows:
        print("  ".join(c.ljust(w) for c, w in zip(cells, widths)))


def main() -> None:
    if not DB.exists():
        raise SystemExit(f"database not found: {DB} (run Scripts/01_build_database.py first)")
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    con = sqlite3.connect(DB)
    try:
        for sql_file in sorted(SQL_DIR.glob(f"{prefix}*.sql")):
            print(f"\n{'=' * 78}\n{sql_file.name}\n{'=' * 78}")
            for i, stmt in enumerate(statements(sql_file.read_text(encoding="utf-8")), start=1):
                print(f"\n-- statement {i}")
                try:
                    cur = con.execute(stmt)
                    if cur.description:
                        print_table(cur)
                    else:
                        print("(statement executed)")
                except sqlite3.Error as e:
                    print(f"SQL ERROR: {e}")
            con.commit()
    finally:
        con.close()


if __name__ == "__main__":
    main()


