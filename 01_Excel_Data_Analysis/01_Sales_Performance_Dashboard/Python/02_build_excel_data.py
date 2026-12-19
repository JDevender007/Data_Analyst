"""Project 01 - build the Excel-layer datasets.

The full transaction detail (~1M rows) stays in CSV; the dashboard works on the
invoice grain (one row per invoice), which reconciles exactly to the totals.

Input : Dataset/cleaned_transactions.csv
Output: Dataset/invoice_data.csv     (one row per invoice)
        Dataset/product_top100.csv  (top 100 products by revenue)
        Dataset/raw_sample.csv      (first 5,000 raw rows, for the Raw_Sample sheet)

Run: python Python/02_build_excel_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "Dataset" / "cleaned_transactions.csv"
RAW = ROOT / "Dataset" / "online_retail_II.xlsx"


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["invoice_date"])

    inv = df.groupby("invoice").agg(
        invoice_date=("invoice_date", "min"),
        country=("country", lambda s: s.mode().iat[0]),
        customer_id=("customer_id", "max"),
        units=("quantity", "sum"),
        revenue=("revenue", "sum"),
        lines=("stock_code", "count"),
    ).reset_index()
    inv["year"] = inv["invoice_date"].dt.year
    inv["month"] = inv["invoice_date"].dt.strftime("%m-%b")
    inv["weekday"] = inv["invoice_date"].dt.strftime("%a")
    inv = inv[["invoice", "invoice_date", "year", "month", "weekday", "country",
               "customer_id", "units", "revenue", "lines"]]
    inv["invoice_date"] = inv["invoice_date"].dt.date
    inv = inv.sort_values(["invoice_date", "invoice"])
    inv.to_csv(ROOT / "Dataset" / "invoice_data.csv", index=False)
    print(f"invoice rows: {len(inv):,} | revenue: {inv['revenue'].sum():,.2f} (should be 19,675,940.59)")
    print(f"units: {inv['units'].sum():,} | countries: {inv['country'].nunique()}")

    prod = df.groupby(["stock_code", "description"]).agg(
        revenue=("revenue", "sum"),
        units=("quantity", "sum"),
        orders=("invoice", "nunique"),
    ).reset_index().sort_values("revenue", ascending=False)
    prod["revenue"] = prod["revenue"].round(2)
    prod.head(100).to_csv(ROOT / "Dataset" / "product_top100.csv", index=False)
    print(f"products: {prod['stock_code'].nunique():,} | saved top 100")

    raw = pd.concat(pd.read_excel(RAW, sheet_name=None).values(), ignore_index=True)
    raw.head(5000).to_csv(ROOT / "Dataset" / "raw_sample.csv", index=False)
    print("raw sample saved: 5,000 rows")


if __name__ == "__main__":
    main()
