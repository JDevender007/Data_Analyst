"""Loading and validation for the e-commerce extracts."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INVOICE_CSV = PROJECT_ROOT / "Dataset" / "raw" / "invoice_data.csv"
PRODUCT_CSV = PROJECT_ROOT / "Dataset" / "raw" / "product_top100.csv"


def load_invoices(path: Path = INVOICE_CSV) -> pd.DataFrame:
    """One row per invoice (order). Validates the schema and types."""
    if not Path(path).exists():
        raise FileNotFoundError(f"{path} not found - see README for the extraction step")
    df = pd.read_csv(path, parse_dates=["invoice_date"])
    required = {"invoice", "invoice_date", "year", "month", "weekday", "country",
                "customer_id", "units", "revenue", "lines"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"invoice data is missing columns: {sorted(missing)}")
    if df["invoice"].duplicated().any():
        raise ValueError("invoice table is not unique on invoice id")
    if (df["revenue"] < 0).any():
        raise ValueError("negative revenue found in the invoice table")
    # the raw 'month' column is a calendar month label without a year;
    # a true time axis needs the year-month from the full date
    df["year_month"] = df["invoice_date"].dt.strftime("%Y-%m")
    return df


def load_products(path: Path = PRODUCT_CSV) -> pd.DataFrame:
    """Top-100 product extract: stock_code, description, revenue, units, orders."""
    if not Path(path).exists():
        raise FileNotFoundError(f"{path} not found - see README for the extraction step")
    df = pd.read_csv(path)
    for col in ("revenue", "units", "orders"):
        if col not in df.columns:
            raise ValueError(f"product data is missing column: {col}")
    return df
