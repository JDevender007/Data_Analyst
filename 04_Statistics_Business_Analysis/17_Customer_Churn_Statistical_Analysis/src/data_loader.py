"""Loading and validation for the Telco churn dataset."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "telco_churn.csv"


def load_data(path: Path = RAW_CSV) -> pd.DataFrame:
    """Load and type the churn dataset.

    Data quirk: TotalCharges contains blank strings for new customers with
    tenure 0 -> coerced to NaN (documented, not silently dropped).
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - see README for the download step")
    df = pd.read_csv(path)
    required = {"customerID", "tenure", "MonthlyCharges", "TotalCharges", "Contract", "Churn"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"dataset is missing columns: {sorted(missing)}")
    if df["customerID"].duplicated().any():
        raise ValueError("duplicate customerID values")

    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["Churn"] = (df["Churn"].str.strip().str.lower() == "yes").astype(int)
    df["tenure_band"] = pd.cut(
        df["tenure"], bins=[-1, 12, 24, 48, 72],
        labels=["0-12m", "13-24m", "25-48m", "49-72m"]).astype(str)
    df.attrs["invalid_total_charges"] = int(df["TotalCharges"].isna().sum())
    return df
