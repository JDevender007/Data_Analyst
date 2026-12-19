"""Project 03 - step 1: clean the Online Retail II transactions.

Input : Dataset/online_retail_ii.zip  (UCI ML Repository, ID 502)
Output: Dataset/cleaned_transactions.csv
        Dataset/data_quality_summary.txt

Run: python Python/01_clean_transactions.py
"""
from pathlib import Path
import zipfile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "Dataset" / "online_retail_ii.zip"
OUT_CSV = ROOT / "Dataset" / "cleaned_transactions.csv"
OUT_SUMMARY = ROOT / "Dataset" / "data_quality_summary.txt"

# Special StockCodes that are not products (postage, discounts, fees, adjustments)
NON_PRODUCT_CODES = {
    "POST", "D", "M", "C2", "DOT", "BANK CHARGES", "S", "PAD", "CRUK",
    "B", "gift_0001_10", "gift_0001_20", "gift_0001_30", "gift_0001_40",
    "gift_0001_50", "gift_0001_80", "gift_0001_90",
}


def main() -> None:
    if not ZIP.exists():
        raise SystemExit(f"dataset zip not found: {ZIP}")

    with zipfile.ZipFile(ZIP) as z:
        xlsx_name = next(n for n in z.namelist() if n.endswith(".xlsx"))
        z.extract(xlsx_name, ROOT / "Dataset")
    xlsx_path = ROOT / "Dataset" / xlsx_name
    sheets = pd.read_excel(xlsx_path, sheet_name=None)
    raw = pd.concat(sheets.values(), ignore_index=True)

    lines = [f"raw rows: {len(raw):,}", f"raw columns: {list(raw.columns)}"]
    df = raw.rename(columns={
        "Invoice": "invoice", "StockCode": "stock_code", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "invoice_date", "Price": "price",
        "Customer ID": "customer_id", "Country": "country",
    })
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["description"] = df["description"].astype("string").str.strip().str.title()

    # 1. exact duplicates
    before = len(df)
    df = df.drop_duplicates()
    lines.append(f"duplicates dropped: {before - len(df):,}")

    # 2. cancellations (invoice starting with C) are returns -> kept aside, excluded from demand
    returns = df[df["invoice"].astype(str).str.upper().str.startswith("C")]
    lines.append(f"cancellation/return rows excluded from demand: {len(returns):,}")
    df = df.drop(returns.index)

    # 3. missing product identity
    before = len(df)
    df = df.dropna(subset=["description"])
    df = df[df["stock_code"].notna() & (df["stock_code"] != "")]
    lines.append(f"rows missing stock_code/description dropped: {before - len(df):,}")

    # 4. non-product codes
    before = len(df)
    df = df[~df["stock_code"].isin(NON_PRODUCT_CODES)]
    lines.append(f"non-product stock codes dropped: {before - len(df):,}")

    # 5. invalid quantities/prices
    before = len(df)
    df = df[(df["quantity"] > 0) & (df["price"] > 0)]
    lines.append(f"rows with quantity<=0 or price<=0 dropped: {before - len(df):,}")

    # 6. types + derived fields
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    df["revenue"] = df["quantity"] * df["price"]
    df["country"] = df["country"].str.strip()

    # 7. extreme-price outliers are legitimate (amazon fee etc. already removed); cap nothing.
    lines += [
        f"clean rows: {len(df):,}",
        f"clean date range: {df['invoice_date'].min()} -> {df['invoice_date'].max()}",
        f"unique stock codes: {df['stock_code'].nunique():,}",
        f"unique invoices: {df['invoice'].nunique():,}",
        f"unique customers: {df['customer_id'].nunique():,} (missing customer_id rows: {df['customer_id'].isna().sum():,})",
        f"total revenue: {df['revenue'].sum():,.2f} GBP",
        f"total units: {df['quantity'].sum():,}",
    ]

    df = df.sort_values(["invoice_date", "invoice", "stock_code"])
    df.to_csv(OUT_CSV, index=False)
    OUT_SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved: {OUT_CSV}")


if __name__ == "__main__":
    main()
