"""Loading and validation for the Superstore retail extract."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_XLSX = PROJECT_ROOT / "Dataset" / "raw" / "Sample_Superstore.xlsx"

REQUIRED = ["Order ID", "Order Date", "Ship Date", "Segment", "Region", "Category",
            "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit"]


def load_raw(path: Path = RAW_XLSX) -> pd.DataFrame:
    """Load the orders extract, verify the schema and add derived columns."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - see README for the dataset source")
    df = pd.read_excel(path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"dataset is missing required columns: {missing}")
    if df["Order ID"].isna().any():
        raise ValueError("missing Order ID values")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    df["year_month"] = df["Order Date"].dt.strftime("%Y-%m")
    df["ship_days"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["margin"] = (df["Profit"] / df["Sales"]).where(df["Sales"] > 0)
    return df
