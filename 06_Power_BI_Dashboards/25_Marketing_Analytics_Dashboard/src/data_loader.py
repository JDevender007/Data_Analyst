"""Load and shape the UCI Online Shoppers extract into the star schema.

Mirrors the M queries in `MarketingAnalytics.SemanticModel`: the same column
names, the same derived columns (Converted, Total Pages, Total Duration,
Page Value Band) and the same dimension contents (Month, VisitorType,
TrafficType). Any divergence between this module and the M code is a bug.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "Dataset" / "raw" / "online_shoppers_intention.csv"

# All twelve calendar months; only ten appear in the extract (no Jan / Apr).
MONTHS = [
    ("Jan", "January", 1, "Q1"), ("Feb", "February", 2, "Q1"),
    ("Mar", "March", 3, "Q1"), ("Apr", "April", 4, "Q2"),
    ("May", "May", 5, "Q2"), ("Jun", "June", 6, "Q2"),
    ("Jul", "July", 7, "Q3"), ("Aug", "August", 8, "Q3"),
    ("Sep", "September", 9, "Q3"), ("Oct", "October", 10, "Q4"),
    ("Nov", "November", 11, "Q4"), ("Dec", "December", 12, "Q4"),
]

VISITOR_TYPES = [
    ("Returning_Visitor", "Returning visitor"),
    ("New_Visitor", "New visitor"),
    ("Other", "Other"),
]

PAGE_VALUE_BANDS = ["0 (no value)", "0-10", "10-50", "50-100", "100+"]

FACT_COLUMNS = [
    "Session Key", "Month Key", "Visitor Type Key", "Traffic Type Key",
    "Administrative", "Administrative Duration", "Informational",
    "Informational Duration", "Product Related", "Product Related Duration",
    "Bounce Rates", "Exit Rates", "Page Values", "Special Day", "Weekend",
    "Converted", "Total Pages", "Total Duration", "Page Value Band",
    "Operating System", "Browser", "Region",
]

_RENAMES = {
    "Administrative_Duration": "Administrative Duration",
    "Informational_Duration": "Informational Duration",
    "ProductRelated": "Product Related",
    "ProductRelated_Duration": "Product Related Duration",
    "BounceRates": "Bounce Rates",
    "ExitRates": "Exit Rates",
    "PageValues": "Page Values",
    "SpecialDay": "Special Day",
    "OperatingSystems": "Operating System",
}


def month_key(month: pd.Series) -> pd.Series:
    """Normalise the raw month labels ("June" -> "Jun") to 3-letter codes."""
    return month.astype(str).str.strip().replace({"June": "Jun"})


def page_value_band(values: pd.Series) -> pd.Series:
    """Bucket Page Values exactly like the M `if` chain."""
    out = pd.Series(PAGE_VALUE_BANDS[-1], index=values.index, dtype="object")
    out[values == 0] = PAGE_VALUE_BANDS[0]
    out[(values > 0) & (values < 10)] = PAGE_VALUE_BANDS[1]
    out[(values >= 10) & (values < 50)] = PAGE_VALUE_BANDS[2]
    out[(values >= 50) & (values < 100)] = PAGE_VALUE_BANDS[3]
    return out


def load_sessions(path: Path | str | None = None) -> pd.DataFrame:
    """Load the CSV and return the Session fact table (22 columns)."""
    df = pd.read_csv(path or RAW_PATH)
    out = df.rename(columns=_RENAMES).copy()

    out["Month Key"] = month_key(out["Month"])
    out["Visitor Type Key"] = out["VisitorType"].astype(str)
    out["Traffic Type Key"] = out["TrafficType"].astype("int64")
    out["Weekend"] = out["Weekend"].astype(bool)
    out["Converted"] = out["Revenue"].astype(bool).astype("int64")
    out["Total Pages"] = (out["Administrative"] + out["Informational"]
                          + out["Product Related"]).astype("int64")
    out["Total Duration"] = (out["Administrative Duration"]
                             + out["Informational Duration"]
                             + out["Product Related Duration"]).astype(float)
    out["Page Value Band"] = page_value_band(out["Page Values"])
    out.insert(0, "Session Key", range(1, len(out) + 1))

    for col in ("Administrative", "Informational", "Product Related",
                "Traffic Type Key", "Operating System", "Browser", "Region"):
        out[col] = out[col].astype("int64")

    return out[FACT_COLUMNS].reset_index(drop=True)


def load_months() -> pd.DataFrame:
    """Month dimension: all twelve months with a chronological index."""
    return pd.DataFrame(MONTHS, columns=["Month Key", "Month Name",
                                         "Month Index", "Quarter"])


def load_visitor_types() -> pd.DataFrame:
    """VisitorType dimension."""
    return pd.DataFrame(VISITOR_TYPES, columns=["Visitor Type Key",
                                               "Visitor Type Label"])


def load_traffic_types() -> pd.DataFrame:
    """TrafficType dimension: the 20 anonymised codes with generic labels."""
    return pd.DataFrame({
        "Traffic Type Key": range(1, 21),
        "Traffic Source": [f"Traffic source {i}" for i in range(1, 21)],
    })


def build_model() -> dict[str, pd.DataFrame]:
    """Build the full star schema: Session fact + three dimensions."""
    return {
        "Session": load_sessions(),
        "Month": load_months(),
        "VisitorType": load_visitor_types(),
        "TrafficType": load_traffic_types(),
    }


def summarise_dimensions(sessions: pd.DataFrame, months: pd.DataFrame,
                         visitors: pd.DataFrame, traffic: pd.DataFrame) -> dict[str, int]:
    """Row/column counts of every table in the model."""
    return {
        "sessions": len(sessions),
        "months": len(months),
        "months_observed": int(sessions["Month Key"].nunique()),
        "visitor_types": len(visitors),
        "traffic_types": len(traffic),
        "traffic_types_observed": int(sessions["Traffic Type Key"].nunique()),
        "fact_columns": sessions.shape[1],
    }
