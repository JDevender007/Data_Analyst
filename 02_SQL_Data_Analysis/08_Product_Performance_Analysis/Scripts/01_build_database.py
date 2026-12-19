"""Project 08 - build the product performance database from the Olist source.

Source: Dataset/olist.sqlite · Target: Database/products.db
Run: python Scripts/01_build_database.py
"""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Dataset" / "olist.sqlite"
TARGET = ROOT / "Database" / "products.db"
SCHEMA = ROOT / "Database" / "schema.sql"

LOADS = [
    ("products", "INSERT INTO products SELECT product_id, product_category_name, product_category_name_english, product_name_lenght, product_description_lenght, product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm FROM src.olist_products"),
    ("orders", "INSERT INTO orders SELECT order_id, order_status, order_purchase_timestamp FROM src.olist_orders"),
    ("order_items", "INSERT INTO order_items SELECT order_id, order_item_id, product_id, seller_id, price, freight_value FROM src.olist_order_items"),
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
