"""Project 03 - validate and prepare the Walmart inventory data.

Input : Dataset/inventory_data.csv
Output: Dataset/cleaned_inventory.csv, Dataset/data_quality_summary.txt

Documented data-quality decisions:
- inventory_level is NULL in 53 rows  -> excluded from stock analysis.
- inventory_level is negative in some rows (invalid stock) -> excluded.
- store_id is unique on every row and store_name has ~4,571 distinct values
  for 5,100 rows: neither is a usable store key. Store-level analysis is
  therefore reported at REGION level; the row is treated as a
  store-product record.

Run: python Python/01_prepare_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "inventory_data.csv"
OUT = ROOT / "Dataset" / "cleaned_inventory.csv"
SUMMARY = ROOT / "Dataset" / "data_quality_summary.txt"

AS_OF = pd.Timestamp("2024-12-31")  # end of the data window


def main() -> None:
    df = pd.read_csv(RAW, parse_dates=["last_restock_date"])
    lines = [
        f"raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns",
        f"nulls in inventory_level: {int(df['inventory_level'].isna().sum())}",
        f"negative inventory_level: {int((df['inventory_level'] < 0).sum())}",
        f"duplicate rows: {int(df.duplicated().sum())}",
        f"unique store_id: {df['store_id'].nunique():,} (rows: {len(df):,}) -> not a usable store key",
        f"unique store_name: {df['store_name'].nunique():,} -> not a usable store key",
        f"products: {df['product_id'].nunique():,} | regions: {df['region'].nunique()}",
        f"date range: {df['last_restock_date'].min()} -> {df['last_restock_date'].max()}",
    ]

    n0 = len(df)
    df = df.drop_duplicates()
    df = df[df["inventory_level"].notna() & (df["inventory_level"] >= 0)]
    lines.append(f"rows excluded (null/negative stock): {n0 - len(df)}")

    # derived analysis columns
    df["inventory_value"] = (df["inventory_level"] * df["price"]).round(2)
    df["stock_to_sales_ratio"] = (df["inventory_level"] / df["units_sold"]).round(2)
    df["stock_status"] = pd.cut(
        df["stock_to_sales_ratio"], bins=[-1, 1, 3, float("inf")],
        labels=["Understock", "Healthy", "Overstock"]).astype(str)
    df["days_since_restock"] = (AS_OF - df["last_restock_date"]).dt.days
    df["restock_age_band"] = pd.cut(
        df["days_since_restock"], bins=[-1, 15, 30, 45, float("inf")],
        labels=["0-15 days", "16-30 days", "31-45 days", "46+ days"]).astype(str)
    df["price_band"] = pd.cut(
        df["price"], bins=[0, 100, 250, 400, float("inf")],
        labels=["< $100", "$100-250", "$250-400", "$400+"]).astype(str)

    # ABC on inventory value at product level, joined back to the rows
    prod = df.groupby("product_id")["inventory_value"].sum().sort_values(ascending=False)
    cum = prod.cumsum() / prod.sum()
    abc = pd.Series("C", index=prod.index)
    abc[cum <= 0.80] = "A"
    abc[(cum > 0.80) & (cum <= 0.95)] = "B"
    df["abc"] = df["product_id"].map(abc)

    df.to_csv(OUT, index=False)
    lines += [
        f"clean rows: {len(df):,}",
        f"total inventory value: {df['inventory_value'].sum():,.2f}",
        f"units in stock: {df['inventory_level'].sum():,.0f} | units sold: {df['units_sold'].sum():,}",
        f"stock status counts: {df['stock_status'].value_counts().to_dict()}",
        f"ABC (inventory value) product counts: {abc.value_counts().to_dict()}",
    ]
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved: {OUT}")


if __name__ == "__main__":
    main()
