"""Load and shape the DataCo supply chain extract into the star schema.

Mirrors the M queries in `SupplyChain.SemanticModel`: the same column names,
the same derived keys (Order Date Key) and the same dimension contents
(Date generated from the date range, Product/Region grouped from the CSV,
ShippingMode static).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "Dataset" / "raw" / "dataCo_supply_chain_curated.csv"

DATE_RANGE_START = "2015-01-01"
DATE_RANGE_END = "2018-02-06"

SHIPPING_MODES = [
    ("Same Day", 0),
    ("First Class", 1),
    ("Second Class", 2),
    ("Standard Class", 4),
]

FACT_COLUMNS = [
    "Order Line Id", "Order Id", "Order Date Key", "Region Key", "Product Key",
    "Shipping Mode Key", "Shipping Date", "Delivery Status", "Late Delivery Risk",
    "Days Shipping Real", "Days Shipping Scheduled", "Quantity", "Sales",
    "Discount", "Profit",
]


def _date_key(dates: pd.Series) -> pd.Series:
    """yyyymmdd integer key, exactly like the M Date.ToText step."""
    return dates.dt.strftime("%Y%m%d").astype("int64")


def load_order_lines(path: Path | str | None = None) -> pd.DataFrame:
    """Load the CSV and return the OrderLine fact table (15 columns)."""
    df = pd.read_csv(path or RAW_PATH)
    out = df.rename(columns={"Order Region": "Region Key",
                            "Shipping Mode": "Shipping Mode Key"}).copy()
    out["Order Date"] = pd.to_datetime(out["Order Date"])
    out["Shipping Date"] = pd.to_datetime(out["Shipping Date"])
    out["Order Date Key"] = _date_key(out["Order Date"])
    out["Late Delivery Risk"] = out["Late Delivery Risk"].astype("int64")
    for col in ("Order Line Id", "Order Id", "Product Key", "Days Shipping Real",
                "Days Shipping Scheduled", "Quantity"):
        out[col] = out[col].astype("int64")
    return out[FACT_COLUMNS].reset_index(drop=True)


def load_date() -> pd.DataFrame:
    """Date dimension: every day from the first order to the last shipment."""
    days = pd.date_range(DATE_RANGE_START, DATE_RANGE_END, freq="D")
    return pd.DataFrame({
        "Date Key": _date_key(pd.Series(days)),
        "Date": days,
        "Year": days.year,
        "Quarter": [f"Q{d.quarter}" for d in days],
        "Month": days.month,
        "Month Name": days.month_name(),
        "Day": days.day,
    })


def load_product(lines: pd.DataFrame) -> pd.DataFrame:
    """Product dimension: 118 products with category and department."""
    dim = (lines[["Product Key"]]
           .merge(_raw_product_attributes(), on="Product Key", how="left")
           .drop_duplicates()
           .sort_values("Product Key")
           .reset_index(drop=True))
    return dim


def _raw_product_attributes() -> pd.DataFrame:
    df = pd.read_csv(RAW_PATH, usecols=["Product Key", "Product", "Category", "Department"])
    return df.drop_duplicates().sort_values("Product Key").reset_index(drop=True)


def load_region(lines: pd.DataFrame) -> pd.DataFrame:
    """Region dimension: 23 regions and their macro market."""
    df = pd.read_csv(RAW_PATH, usecols=["Order Region", "Market"])
    return (df.rename(columns={"Order Region": "Region Key"})
            .drop_duplicates()
            .sort_values("Region Key")
            .reset_index(drop=True))


def load_shipping_modes() -> pd.DataFrame:
    """ShippingMode dimension: the four modes and the days they promise."""
    return pd.DataFrame(SHIPPING_MODES, columns=["Shipping Mode Key", "Scheduled Days"])


def build_model() -> dict[str, pd.DataFrame]:
    """Build the full star schema: OrderLine fact + four dimensions."""
    lines = load_order_lines()
    return {
        "OrderLine": lines,
        "Date": load_date(),
        "Product": load_product(lines),
        "Region": load_region(lines),
        "ShippingMode": load_shipping_modes(),
    }


def summarise_dimensions(lines: pd.DataFrame, date: pd.DataFrame,
                         product: pd.DataFrame, region: pd.DataFrame,
                         mode: pd.DataFrame) -> dict[str, int]:
    """Row/column counts of every table in the model."""
    return {
        "order_lines": len(lines),
        "orders": int(lines["Order Id"].nunique()),
        "date_days": len(date),
        "products": len(product),
        "regions": len(region),
        "markets": int(region["Market"].nunique()),
        "shipping_modes": len(mode),
        "fact_columns": lines.shape[1],
    }
