"""Load the Superstore extract and expose the dimensions the Tableau workbook uses.

The Tableau workbook (`Tableau/Superstore.twb`) reads the same CSV directly;
this module is the Python twin used for the analysis outputs and the tests.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "Dataset" / "raw" / "superstore.csv"

DATE_COLUMNS = ["Order Date", "Ship Date"]
MEASURE_COLUMNS = ["Sales", "Quantity", "Discount", "Profit"]


def load_orders(path: Path | str | None = None) -> pd.DataFrame:
    """Load the 9,994-row Superstore extract with typed dates."""
    df = pd.read_csv(path or RAW_PATH)
    for col in DATE_COLUMNS:
        df[col] = pd.to_datetime(df[col], format="%m/%d/%Y")
    for col in MEASURE_COLUMNS:
        df[col] = df[col].astype(float)
    df["Quantity"] = df["Quantity"].astype("int64")
    df["Order Month"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    return df


def summarise(df: pd.DataFrame) -> dict[str, int]:
    """Cardinality snapshot of the dataset and the dimensions it exposes."""
    return {
        "order_lines": len(df),
        "orders": int(df["Order ID"].nunique()),
        "customers": int(df["Customer ID"].nunique()),
        "products": int(df["Product ID"].nunique()),
        "cities": int(df["City"].nunique()),
        "states": int(df["State"].nunique()),
        "regions": int(df["Region"].nunique()),
        "categories": int(df["Category"].nunique()),
        "sub_categories": int(df["Sub-Category"].nunique()),
        "segments": int(df["Segment"].nunique()),
        "months": int(df["Order Month"].nunique()),
    }
