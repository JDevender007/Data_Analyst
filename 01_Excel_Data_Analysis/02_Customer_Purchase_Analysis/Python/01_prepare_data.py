"""Project 02 - validate and prepare the Shopping Trends purchase data.

Input : Dataset/shopping_trends.csv
Output: Dataset/cleaned_purchases.csv, Dataset/data_quality_summary.txt

Run: python Python/01_prepare_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "shopping_trends.csv"
OUT = ROOT / "Dataset" / "cleaned_purchases.csv"
SUMMARY = ROOT / "Dataset" / "data_quality_summary.txt"


def age_group(age: int) -> str:
    if age <= 25:
        return "18-25"
    if age <= 35:
        return "26-35"
    if age <= 45:
        return "36-45"
    if age <= 55:
        return "46-55"
    return "56+"


def main() -> None:
    df = pd.read_csv(RAW)
    lines = [
        f"raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns",
        f"missing values: {int(df.isna().sum().sum())}",
        f"duplicate rows: {int(df.duplicated().sum())}",
        f"unique customer IDs: {df['Customer ID'].nunique():,} (rows: {len(df):,})",
        f"purchase amount: min {df['Purchase Amount (USD)'].min()} max {df['Purchase Amount (USD)'].max()} "
        f"total {df['Purchase Amount (USD)'].sum():,} mean {df['Purchase Amount (USD)'].mean():.2f}",
        f"review rating: min {df['Review Rating'].min()} max {df['Review Rating'].max()} mean {df['Review Rating'].mean():.2f}",
    ]
    df = df.drop_duplicates()
    df["Age Group"] = df["Age"].map(age_group)
    df.to_csv(OUT, index=False)
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved: {OUT}")


if __name__ == "__main__":
    main()
