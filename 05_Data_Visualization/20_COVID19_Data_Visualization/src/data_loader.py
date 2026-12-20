"""Loading and validation for the JHU/OWID COVID-19 daily data."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "Dataset" / "raw"
FULL_CSV = RAW_DIR / "jhu_full_data.csv"
LOCATIONS_CSV = RAW_DIR / "jhu_locations.csv"

CONTINENTS = ["Africa", "Asia", "Europe", "North America", "South America", "Oceania"]
WORLD_START = pd.Timestamp("2020-01-22")
WORLD_END = pd.Timestamp("2023-03-09")


def load_data() -> pd.DataFrame:
    """Daily case/death data merged with continent + population, country rows only."""
    for path in (FULL_CSV, LOCATIONS_CSV):
        if not path.exists():
            raise FileNotFoundError(f"{path} not found")
    df = pd.read_csv(FULL_CSV, parse_dates=["date"])
    loc = pd.read_csv(LOCATIONS_CSV)

    if df.empty:
        raise ValueError("full_data.csv is empty")
    required = {"date", "location", "new_cases", "new_deaths", "total_cases", "total_deaths"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {missing}")

    merged = df.merge(loc[["location", "continent", "population"]], on="location", how="left")
    # keep real countries only (drops 'World' and continent aggregates)
    merged = merged[merged["continent"].isin(CONTINENTS)].copy()

    for col in ("new_cases", "new_deaths", "total_cases", "total_deaths"):
        merged[col] = merged[col].fillna(0)
    # reporting corrections can show as negative daily counts
    merged["new_cases"] = merged["new_cases"].clip(lower=0)
    merged["new_deaths"] = merged["new_deaths"].clip(lower=0)

    merged = merged.sort_values(["location", "date"]).reset_index(drop=True)
    return merged
