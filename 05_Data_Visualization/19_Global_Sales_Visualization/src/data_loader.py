"""Loading and validation for the Global Superstore orders."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "GlobalSuperstore-Orders.csv"

EXPECTED_COLUMNS = [
    "Row ID", "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
    "Customer Name", "Segment", "City", "State", "Country", "Postal Code",
    "Market", "Region", "Product ID", "Category", "Sub-Category", "Product Name",
    "Sales", "Quantity", "Discount", "Profit", "Shipping Cost", "Order Priority",
]


def load_orders(path: Path = RAW_CSV) -> pd.DataFrame:
    """Load the orders (latin-1 encoded), validated for schema and dates."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    df = pd.read_csv(path, encoding="latin-1", parse_dates=["Order Date"])

    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if df.empty:
        raise ValueError("dataset is empty")
    if df["Sales"].isna().any():
        raise ValueError("missing sales values")

    df = df.sort_values("Order Date").reset_index(drop=True)
    return df
