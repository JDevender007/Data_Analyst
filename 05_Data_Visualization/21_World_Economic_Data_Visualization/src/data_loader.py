"""Loading and validation for the World Bank indicator extracts."""
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "Dataset" / "raw"

INDICATORS = {
    "gdp_usd": "NY.GDP.MKTP.CD",
    "gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "population": "SP.POP.TOTL",
    "inflation": "FP.CPI.TOTL.ZG",
    "unemployment": "SL.UEM.TOTL.ZS",
}
MIN_YEAR, MAX_YEAR = 2000, 2024


def load_countries() -> pd.DataFrame:
    path = RAW_DIR / "wb_countries.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} - run Scripts/fetch_worldbank.py first")
    cty = pd.read_csv(path)
    cty["region"] = cty["region"].str.strip()
    cty["income"] = cty["income"].str.strip()
    # the API returns aggregates (World, income groups...) with region == "Aggregates"
    real = cty[cty["region"].notna() & (cty["region"] != "Aggregates")].copy()
    if real.empty:
        raise ValueError("no real countries after filtering aggregates")
    return real.reset_index(drop=True)


def load_indicator(name: str) -> pd.DataFrame:
    if name not in INDICATORS:
        raise KeyError(f"unknown indicator {name!r}; choose from {list(INDICATORS)}")
    path = RAW_DIR / f"wb_{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"{path} - run Scripts/fetch_worldbank.py first")
    df = pd.read_csv(path)
    df = df[(df["year"] >= MIN_YEAR) & (df["year"] <= MAX_YEAR)]
    if df.empty:
        raise ValueError(f"{name}: no rows in {MIN_YEAR}-{MAX_YEAR}")
    df = df.drop(columns=["iso3"])  # WB internal 2-char code, replaced below
    # NOTE: the indicator endpoint returns World Bank's internal 2-char country
    # codes while /country returns ISO-3, so we join on the canonical WB name
    # (aggregates like "World" have no match in the filtered country list and
    # drop out here).
    cty = load_countries()[["iso3", "name", "region", "income"]]
    df = df.merge(cty, left_on="country", right_on="name", how="inner")
    df = df.drop(columns="name")
    if df.empty:
        raise ValueError(f"{name}: no rows survived the country join")
    return df.reset_index(drop=True)


def latest_values(name: str) -> pd.DataFrame:
    """Most recent non-null value per country for one indicator."""
    df = load_indicator(name).dropna(subset=["value"])
    out = (df.sort_values("year").groupby(["iso3", "country"], as_index=False)
           .tail(1)[["iso3", "country", "region", "income", "year", "value"]]
           .rename(columns={"year": "value_year", "value": name}))
    return out.sort_values(name, ascending=False).reset_index(drop=True)
