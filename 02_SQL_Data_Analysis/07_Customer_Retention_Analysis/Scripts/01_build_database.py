"""Project 07 - build the retention database from the Olist source.

Source: Dataset/olist.sqlite  (public Olist dataset)
Target: Database/retention.db

Run: python Scripts/01_build_database.py
"""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Dataset" / "olist.sqlite"
TARGET = ROOT / "Database" / "retention.db"
SCHEMA = ROOT / "Database" / "schema.sql"

LOADS = [
    ("customers", "INSERT INTO customers SELECT customer_id, customer_unique_id, customer_city, customer_state FROM src.olist_customers"),
    ("orders", "INSERT INTO orders SELECT order_id, customer_id, order_status, order_purchase_timestamp FROM src.olist_orders"),
    ("order_items", "INSERT INTO order_items SELECT order_id, order_item_id, product_id, price, freight_value FROM src.olist_order_items"),
    ("payments", "INSERT INTO payments SELECT order_id, payment_sequential, payment_type, payment_value FROM src.olist_order_payments"),
]


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"source database not found: {SOURCE}")
    if TARGET.exists():
        TARGET.unlink()
    con = sqlite3.connect(TARGET)
    try:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        con.execute(f"ATTACH DATABASE '{SOURCE.as_posix()}' AS src")
        for table, sql in LOADS:
            con.execute(sql)
            n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table:12} loaded: {n:>8,} rows")
        con.commit()
        print("\nintegrity_check:", con.execute("PRAGMA integrity_check").fetchone()[0])
    finally:
        con.close()
    print(f"database ready: {TARGET}")


if __name__ == "__main__":
    main()
