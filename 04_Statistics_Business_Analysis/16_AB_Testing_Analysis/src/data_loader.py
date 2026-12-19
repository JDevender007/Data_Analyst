"""Loading and validation for the Cookie Cats A/B experiment."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = PROJECT_ROOT / "Dataset" / "raw" / "cookie_cats.csv"

CONTROL, TREATMENT = "gate_30", "gate_40"


def load_data(path: Path = RAW_CSV) -> pd.DataFrame:
    """Load the experiment: 90,189 players, gate position randomised.

    control   = gate_30 (gate at level 30 - the status quo)
    treatment = gate_40 (gate moved later, to level 40)
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - see README for the dataset download")
    df = pd.read_csv(path)
    missing = {"userid", "version", "sum_gamerounds", "retention_1", "retention_7"} - set(df.columns)
    if missing:
        raise ValueError(f"dataset is missing columns: {sorted(missing)}")
    if set(df["version"].unique()) != {CONTROL, TREATMENT}:
        raise ValueError(f"expected exactly two groups {CONTROL}/{TREATMENT}")
    if df["userid"].duplicated().any():
        raise ValueError("duplicate user ids found")
    for col in ("retention_1", "retention_7"):
        df[col] = df[col].astype(int)
    if (df["sum_gamerounds"] < 0).any():
        raise ValueError("negative game rounds")
    return df


def group_sizes(df: pd.DataFrame) -> pd.Series:
    return df["version"].value_counts()
