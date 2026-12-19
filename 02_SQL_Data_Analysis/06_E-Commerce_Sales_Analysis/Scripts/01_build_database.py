"""Project 06 - build the project e-commerce database from the Olist source.

Source : Dataset/olist.sqlite  (public Olist dataset, downloaded from Hugging Face)
Target : Database/ecommerce.db (SQLite, schema from Database/schema.sql)

The heavy lifting is done in SQL: the source database is ATTACHed and rows are
copied with INSERT .. SELECT. Geolocation (1M rows) is intentionally excluded:
customer state/city already live in the customers table.

Run: python Scripts/01_build_database.py
"""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Dataset" / "olist.sqlite"
TARGET = ROOT / "Database" / "ecommerce.db"
SCHEMA = ROOT / "Database" / "schema.sql"

LOADS = [
    ("customers", """
        INSERT INTO customers
        SELECT customer_id, customer_unique_id, customer_zip_code_prefix, customer_city, customer_state
        FROM src.olist_customers"""),
    ("products", """
        INSERT INTO products
        SELECT product_id, product_category_name, product_category_name_english,
               product_name_lenght, product_description_lenght, product_photos_qty,
               product_weight_g, product_length_cm, product_height_cm, product_width_cm
        FROM src.olist_products"""),
    ("orders", """
        INSERT INTO orders
        SELECT order_id, customer_id, order_status, order_purchase_timestamp, order_approved_at,
               order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date
        FROM src.olist_orders"""),
    ("order_items", """
        INSERT INTO order_items
        SELECT order_id, order_item_id, product_id, seller_id, shipping_limit_date, price, freight_value
        FROM src.olist_order_items"""),
    ("payments", """
        INSERT INTO payments
        SELECT order_id, payment_sequential, payment_type, payment_installments, payment_value
        FROM src.olist_order_payments"""),
    ("reviews", """
        INSERT INTO reviews
        SELECT review_id, order_id, review_score, review_creation_date, review_answer_timestamp
        FROM src.olist_order_reviews"""),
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
        # integrity report
        print("\nintegrity_check:", con.execute("PRAGMA integrity_check").fetchone()[0])
        orphans = con.execute("""
            SELECT COUNT(*) FROM orders o
            LEFT JOIN customers c ON c.customer_id = o.customer_id
            WHERE c.customer_id IS NULL""").fetchone()[0]
        print("orders without a customer (should be 0):", orphans)
    finally:
        con.close()
    print(f"\ndatabase ready: {TARGET}")


if __name__ == "__main__":
    main()
