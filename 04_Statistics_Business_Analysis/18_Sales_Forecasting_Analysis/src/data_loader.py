"""Loading and validation for the monthly sales series."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "monthly_sales.csv"


def load_monthly(path: Path = RAW_CSV) -> pd.Series:
    """Load the monthly sales series indexed by month, validated as contiguous."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - run Scripts/prepare_series.py first")
    df = pd.read_csv(path, parse_dates=["month"])
    df = df.sort_values("month")
    series = df.set_index(df["month"].dt.to_period("M"))["sales"]

    expected = pd.period_range(series.index.min(), series.index.max(), freq="M")
    if len(expected) != len(series):
        raise ValueError("the monthly series has gaps - expected contiguous months")
    if series.isna().any():
        raise ValueError("missing sales values in the series")
    series.name = "sales"
    return series
