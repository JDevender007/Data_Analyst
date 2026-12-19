"""Project 18 - build the monthly sales series from the Superstore extract.

Input : Dataset/raw/Sample_Superstore.xlsx (same public retail sample as Project 13)
Output: Dataset/raw/monthly_sales.csv  (one row per month: sales, profit, orders)

Run: python Scripts/prepare_series.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "raw" / "Sample_Superstore.xlsx"
OUT = ROOT / "Dataset" / "raw" / "monthly_sales.csv"


def main() -> None:
    df = pd.read_excel(RAW, parse_dates=["Order Date"])
    monthly = (df.set_index("Order Date")
               .resample("ME")
               .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), orders=("Order ID", "nunique"))
               .reset_index()
               .rename(columns={"Order Date": "month"}))
    monthly["month"] = monthly["month"].dt.to_period("M").astype(str)
    monthly[["sales", "profit"]] = monthly[["sales", "profit"]].round(2)
    monthly.to_csv(OUT, index=False)
    print(monthly.to_string(index=False))
    print(f"\nmonths: {len(monthly)} | total sales: {monthly['sales'].sum():,.2f}")
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
