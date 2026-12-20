"""Data loading for the Executive Sales Dashboard project.

Loads the Sample Superstore order lines (CSV mirror of the source workbook)
that feeds the Power BI semantic model, plus small derived frames used by
the analysis and validation steps.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "Dataset" / "raw" / "superstore_orders.csv"

DATE_COLUMNS = ["Order Date", "Ship Date"]
NUMERIC_COLUMNS = ["Sales", "Quantity", "Discount", "Profit"]
KEY_COLUMNS = ["Order ID", "Customer ID", "Product ID"]


def load_orders(path: Path | str = DATA_PATH) -> pd.DataFrame:
    """Load the order lines and apply analysis-ready typing.

    Returns
    -------
    pandas.DataFrame
        9,994 rows x 21 columns with datetime dates and numeric measures.
    """
    df = pd.read_csv(path, encoding="utf-8")
    for col in DATE_COLUMNS:
        df[col] = pd.to_datetime(df[col])
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col])
    return df


def summarise_dimensions(df: pd.DataFrame) -> dict[str, int]:
    """Cardinality snapshot of the star schema dimensions."""
    return {
        "rows": int(len(df)),
        "orders": int(df["Order ID"].nunique()),
        "customers": int(df["Customer ID"].nunique()),
        "products": int(df["Product ID"].nunique()),
        "categories": int(df["Category"].nunique()),
        "sub_categories": int(df["Sub-Category"].nunique()),
        "regions": int(df["Region"].nunique()),
        "segments": int(df["Segment"].nunique()),
    }
