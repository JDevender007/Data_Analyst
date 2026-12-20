"""KPI analysis mirroring the measures defined in the semantic model.

Every metric computed here is the pandas equivalent of a DAX measure in
``ExecutiveSales.SemanticModel`` (Total Sales, Total Profit, Profit Margin %,
Total Orders, Avg Order Value, Avg Discount) so the model's numbers can be
cross-checked against the raw data outside Power BI.
"""

from __future__ import annotations

import pandas as pd

from src.data_loader import load_orders


def core_kpis(df: pd.DataFrame | None = None) -> dict[str, float]:
    """Report-level totals, matching the four KPI cards on the dashboard."""
    if df is None:
        df = load_orders()
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    orders = int(df["Order ID"].nunique())
    return {
        "total_sales": round(sales, 2),
        "total_profit": round(profit, 2),
        "profit_margin_pct": round(profit / sales, 6),
        "total_orders": orders,
        "total_quantity": int(df["Quantity"].sum()),
        "avg_order_value": round(sales / orders, 2),
        "avg_discount": round(float(df["Discount"].mean()), 6),
        "distinct_customers": int(df["Customer ID"].nunique()),
    }


def sales_by_year(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Annual sales/profit with the year-over-year growth the model measures."""
    if df is None:
        df = load_orders()
    grouped = (
        df.groupby(df["Order Date"].dt.year)
        .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
             orders=("Order ID", "nunique"))
        .reset_index()
        .rename(columns={"Order Date": "year"})
    )
    grouped["profit_margin_pct"] = grouped["total_profit"] / grouped["total_sales"]
    grouped["sales_last_year"] = grouped["total_sales"].shift(1)
    grouped["yoy_growth_pct"] = (
        (grouped["total_sales"] - grouped["sales_last_year"]) / grouped["sales_last_year"]
    )
    return grouped.round(4)


def performance_by_region(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Regional breakdown backing the dashboard's detail table."""
    if df is None:
        df = load_orders()
    grouped = (
        df.groupby("Region")
        .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
             orders=("Order ID", "nunique"))
        .reset_index()
    )
    grouped["profit_margin_pct"] = grouped["total_profit"] / grouped["total_sales"]
    return grouped.sort_values("total_sales", ascending=False).round(4)


def top_subcategories(df: pd.DataFrame | None = None, n: int = 10) -> pd.DataFrame:
    """Top sub-categories by sales, backing the dashboard's bar chart."""
    if df is None:
        df = load_orders()
    grouped = (
        df.groupby("Sub-Category")
        .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"))
        .reset_index()
        .sort_values("total_sales", ascending=False)
    )
    grouped["profit_margin_pct"] = grouped["total_profit"] / grouped["total_sales"]
    return grouped.head(n).round(4)


def monthly_trend(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Monthly sales/profit series for the dashboard's trend line."""
    if df is None:
        df = load_orders()
    monthly = df.resample("MS", on="Order Date").agg(
        total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
        orders=("Order ID", "nunique"),
    )
    monthly["profit_margin_pct"] = monthly["total_profit"] / monthly["total_sales"]
    return monthly.round(4).reset_index()
