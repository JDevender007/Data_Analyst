"""Loading and schema validation for the Olist customer-order extract."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "olist_customer_orders.csv"

REQUIRED_COLUMNS = [
    "customer_unique_id", "customer_city", "customer_state", "order_id",
    "purchase_ts", "order_status", "order_value", "items", "main_category", "review_score",
]


def load_raw(path: Path | str = RAW_CSV) -> pd.DataFrame:
    """Load the raw extract and verify its schema.

    Raises FileNotFoundError with a helpful message and ValueError on schema drift.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found - run Scripts/extract_dataset.py --source <olist.sqlite> first"
        )
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"dataset is missing required columns: {missing}")
    return df
