"""Loading and validation for the bank marketing campaign data."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "bank-additional-full.csv"

REQUIRED = ["age", "job", "marital", "education", "default", "housing", "loan", "contact",
            "month", "day_of_week", "duration", "campaign", "pdays", "previous", "poutcome",
            "emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed", "y"]

MONTH_ORDER = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
DAY_ORDER = ["mon", "tue", "wed", "thu", "fri"]


def load_raw(path: Path = RAW_CSV) -> pd.DataFrame:
    """Load the ';'-separated campaign file, validate the schema, add derived columns."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - see README for the dataset download")
    df = pd.read_csv(path, sep=";")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"dataset is missing required columns: {missing}")
    if not set(df["y"].unique()) <= {"yes", "no"}:
        raise ValueError("target column y must contain only 'yes'/'no'")
    df["subscribed"] = (df["y"] == "yes").astype(int)
    df["campaign_band"] = pd.cut(df["campaign"], bins=[0, 1, 3, 6, 100],
                                labels=["1 contact", "2-3", "4-6", "7+"])
    df["duration_min"] = (df["duration"] / 60).round(1)
    return df
