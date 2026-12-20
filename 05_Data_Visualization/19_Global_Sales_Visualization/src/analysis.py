"""Aggregations used by the visualizations."""
import pandas as pd

PERIOD_START, PERIOD_END = pd.Timestamp("2011-01-01"), pd.Timestamp("2014-12-31")


def validate_period(df: pd.DataFrame) -> None:
    if df["Order Date"].min() > PERIOD_START or df["Order Date"].max() < PERIOD_END:
        raise ValueError("unexpected order-date range for the Global Superstore extract")


def by_market(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("Market", as_index=False).agg(
        sales=("Sales", "sum"), profit=("Profit", "sum"),
        orders=("Order ID", "nunique"), countries=("Country", "nunique"))
    out["margin_pct"] = (out["profit"] / out["sales"] * 100).round(2)
    return out.sort_values("sales", ascending=False)


def top_countries(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    out = df.groupby(["Country", "Market"], as_index=False).agg(
        sales=("Sales", "sum"), profit=("Profit", "sum"))
    out["margin_pct"] = (out["profit"] / out["sales"] * 100).round(2)
    return out.sort_values("sales", ascending=False).head(n)


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.set_index("Order Date").resample("ME")
           .agg(sales=("Sales", "sum"), profit=("Profit", "sum"),
                orders=("Order ID", "nunique")).reset_index())
    out["year"] = out["Order Date"].dt.year
    return out


def yearly_growth(monthly: pd.DataFrame) -> pd.DataFrame:
    out = monthly.groupby("year", as_index=False).agg(sales=("sales", "sum"))
    out["yoy_pct"] = out["sales"].pct_change() * 100
    return out.round(1)


def category_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return (df.pivot_table(index="Sub-Category", columns="Category",
                           values="Sales", aggfunc="sum")
            .fillna(0).round(0))


def segment_split(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("Segment", as_index=False).agg(
        sales=("Sales", "sum"), profit=("Profit", "sum"))
    out["share_pct"] = (out["sales"] / out["sales"].sum() * 100).round(1)
    return out.sort_values("sales", ascending=False)


def ship_mode_stats(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("Ship Mode", as_index=False).agg(
        orders=("Order ID", "nunique"), sales=("Sales", "sum"),
        avg_shipping=("Shipping Cost", "mean"), avg_discount=("Discount", "mean"))
    return out.sort_values("orders", ascending=False)


def discount_vs_margin(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["margin_pct"] = (out["Profit"] / out["Sales"] * 100).clip(-100, 100)
    return out[["Discount", "margin_pct", "Category", "Sales"]]


def country_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per-country totals for the choropleth (one row per country)."""
    markets = df.groupby("Country")["Market"].first()  # a few countries appear in 2 markets
    out = df.groupby("Country", as_index=False).agg(
        sales=("Sales", "sum"), profit=("Profit", "sum"))
    out["Market"] = out["Country"].map(markets)
    out["margin_pct"] = (out["profit"] / out["sales"] * 100).round(2)
    return out.sort_values("sales", ascending=False)
