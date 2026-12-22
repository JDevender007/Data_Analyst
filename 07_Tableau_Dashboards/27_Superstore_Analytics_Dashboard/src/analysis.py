"""Analytical queries that reproduce every worksheet in the Tableau workbook.

Each function returns the same aggregate Tableau computes for the matching
sheet, so the Python outputs and the TWB can be cross-checked.
"""

from __future__ import annotations

import pandas as pd


def core_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Headline measures for the dashboard."""
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    return {
        "order_lines": len(df),
        "orders": int(df["Order ID"].nunique()),
        "customers": int(df["Customer ID"].nunique()),
        "total_sales": sales,
        "total_profit": profit,
        "profit_margin": profit / sales,
        "avg_discount": float(df["Discount"].mean()),
        "loss_line_share": float((df["Profit"] < 0).mean()),
    }


def sales_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Sheet 'Sales by Category': SUM(Sales) per Category, sorted desc."""
    g = (df.groupby("Category", as_index=False)
         .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
              order_lines=("Sales", "size")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("total_sales", ascending=False).reset_index(drop=True)


def profit_by_region(df: pd.DataFrame) -> pd.DataFrame:
    """Sheet 'Profit by Region': SUM(Profit) per Region."""
    g = (df.groupby("Region", as_index=False)
         .agg(total_profit=("Profit", "sum"), total_sales=("Sales", "sum"),
              order_lines=("Sales", "size")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("total_profit", ascending=False).reset_index(drop=True)


def sales_by_segment(df: pd.DataFrame) -> pd.DataFrame:
    """Sheet 'Sales by Segment': SUM(Sales) per Segment."""
    g = (df.groupby("Segment", as_index=False)
         .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
              customers=("Customer ID", "nunique")))
    g["share"] = g["total_sales"] / g["total_sales"].sum()
    return g.sort_values("total_sales", ascending=False).reset_index(drop=True)


def monthly_sales(df: pd.DataFrame) -> pd.DataFrame:
    """Sheet 'Sales Trend by Month': SUM(Sales) per month."""
    g = (df.groupby("Order Month", as_index=False)
         .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
              order_lines=("Sales", "size")))
    return g.sort_values("Order Month").reset_index(drop=True)


def profit_by_subcategory(df: pd.DataFrame) -> pd.DataFrame:
    """Sheet 'Profit by Sub-Category': SUM(Profit) per Sub-Category."""
    g = (df.groupby("Sub-Category", as_index=False)
         .agg(total_profit=("Profit", "sum"), total_sales=("Sales", "sum"),
              order_lines=("Sales", "size")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("total_profit").reset_index(drop=True)


def subcategory_segment_profit(df: pd.DataFrame) -> pd.DataFrame:
    """Stacked-bar breakdown: SUM(Profit) per Sub-Category x Segment."""
    g = (df.groupby(["Sub-Category", "Segment"], as_index=False)
         .agg(total_profit=("Profit", "sum")))
    return g


def discount_bands(df: pd.DataFrame) -> pd.DataFrame:
    """Profit behaviour across discount levels - the classic Superstore lesson."""
    labels = ["0%", "1-10%", "11-20%", "21-30%", "31-40%", "41-50%", "51%+"]
    bins = [-0.001, 0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 1.0]
    d = df.assign(band=pd.cut(df["Discount"], bins=bins, labels=labels,
                             include_lowest=True))
    g = (d.groupby("band", observed=True, as_index=False)
         .agg(order_lines=("Profit", "size"), total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    g["loss_share"] = (d.groupby("band", observed=True)["Profit"]
                       .apply(lambda s: float((s < 0).mean())).values)
    g["band"] = g["band"].astype(str)
    return g


def top_customers(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Largest customers by sales, with their profit."""
    g = (df.groupby(["Customer ID", "Customer Name"], as_index=False)
         .agg(total_sales=("Sales", "sum"), total_profit=("Profit", "sum"),
              orders=("Order ID", "nunique")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.nlargest(n, "total_sales").reset_index(drop=True)


def loss_concentration(df: pd.DataFrame) -> dict[str, float]:
    """How much profit the losing lines destroy."""
    losing = df["Profit"] < 0
    return {
        "loss_lines": int(losing.sum()),
        "loss_line_share": float(losing.mean()),
        "loss_amount": float(df.loc[losing, "Profit"].sum()),
        "gross_profit": float(df.loc[~losing, "Profit"].sum()),
        "net_profit": float(df["Profit"].sum()),
    }
