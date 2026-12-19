"""Extract the customer-order dataset for this project from the Olist source.

The source is the public Olist SQLite database (see README). The extract is
small enough to commit, so the project runs without the 199 MB source file.

Usage:
    python Scripts/extract_dataset.py --source "D:\\...\\olist.sqlite"

Output: Dataset/raw/olist_customer_orders.csv
"""
from argparse import ArgumentParser
from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Dataset" / "raw" / "olist_customer_orders.csv"

QUERY = """
SELECT
    c.customer_unique_id,
    c.customer_city,
    c.customer_state,
    o.order_id,
    o.order_purchase_timestamp AS purchase_ts,
    o.order_status,
    (SELECT ROUND(SUM(p.payment_value), 2)
       FROM olist_order_payments p WHERE p.order_id = o.order_id) AS order_value,
    (SELECT COUNT(*)
       FROM olist_order_items i WHERE i.order_id = o.order_id) AS items,
    (SELECT pr.product_category_name_english
       FROM olist_order_items i
       JOIN olist_products pr ON pr.product_id = i.product_id
      WHERE i.order_id = o.order_id
      ORDER BY i.price DESC LIMIT 1) AS main_category,
    (SELECT MAX(r.review_score)
       FROM olist_order_reviews r WHERE r.order_id = o.order_id) AS review_score
FROM olist_customers c
JOIN olist_orders o ON o.customer_id = c.customer_id
ORDER BY o.order_purchase_timestamp
"""


def main() -> None:
    ap = ArgumentParser()
    ap.add_argument("--source", required=True, help="path to olist.sqlite")
    args = ap.parse_args()
    src = Path(args.source)
    if not src.exists():
        raise SystemExit(f"source not found: {src}")
    con = sqlite3.connect(src)
    try:
        df = pd.read_sql_query(QUERY, con)
    finally:
        con.close()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"rows: {len(df):,} | columns: {df.shape[1]}")
    print(df.dtypes.to_string())
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
