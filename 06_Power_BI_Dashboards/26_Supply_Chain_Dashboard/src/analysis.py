"""Analytical queries over the OrderLine star schema.

Every function reproduces one of the eight DAX measures (or a cut the report
shows) in pandas, so the Power BI model and the Python outputs can be
cross-checked against each other.
"""

from __future__ import annotations

import pandas as pd


def core_kpis(lines: pd.DataFrame) -> dict[str, float]:
    """The headline measures: volume, revenue, profit and delivery."""
    n = len(lines)
    sales = float(lines["Sales"].sum())
    profit = float(lines["Profit"].sum())
    return {
        "order_lines": n,
        "orders": int(lines["Order Id"].nunique()),
        "total_sales": sales,
        "total_profit": profit,
        "profit_margin": profit / sales,
        "late_delivery_rate": float(lines["Late Delivery Risk"].mean()),
        "avg_shipping_days": float(lines["Days Shipping Real"].mean()),
        "avg_delay_days": float(lines["Days Shipping Real"].mean()
                                - lines["Days Shipping Scheduled"].mean()),
    }


def shipping_summary(lines: pd.DataFrame, modes: pd.DataFrame) -> pd.DataFrame:
    """Lines, late rate and delay per shipping mode, worst late rate first."""
    g = (lines.groupby("Shipping Mode Key", as_index=False)
         .agg(order_lines=("Late Delivery Risk", "size"),
              late_lines=("Late Delivery Risk", "sum"),
              avg_real_days=("Days Shipping Real", "mean"),
              avg_scheduled_days=("Days Shipping Scheduled", "mean")))
    g["late_rate"] = g["late_lines"] / g["order_lines"]
    g["avg_delay_days"] = g["avg_real_days"] - g["avg_scheduled_days"]
    g = g.merge(modes, on="Shipping Mode Key", how="left")
    return g.sort_values("late_rate", ascending=False).reset_index(drop=True)


def market_summary(lines: pd.DataFrame, region: pd.DataFrame) -> pd.DataFrame:
    """Lines, sales, profit and late rate per macro market."""
    merged = lines.merge(region, on="Region Key", how="left")
    g = (merged.groupby("Market", as_index=False)
         .agg(order_lines=("Sales", "size"),
              orders=("Order Id", "nunique"),
              total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum"),
              late_rate=("Late Delivery Risk", "mean")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("total_sales", ascending=False).reset_index(drop=True)


def department_summary(lines: pd.DataFrame, product: pd.DataFrame) -> pd.DataFrame:
    """Lines, sales, profit and margin per department."""
    merged = lines.merge(product, on="Product Key", how="left")
    g = (merged.groupby("Department", as_index=False)
         .agg(order_lines=("Sales", "size"),
              total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("total_sales", ascending=False).reset_index(drop=True)


def monthly_trend(lines: pd.DataFrame, date: pd.DataFrame) -> pd.DataFrame:
    """Sales, profit and late rate per calendar month (37 observed months)."""
    merged = lines.merge(date[["Date Key", "Date"]], left_on="Order Date Key",
                         right_on="Date Key", how="left")
    merged["Year Month"] = merged["Date"].dt.to_period("M").astype(str)
    g = (merged.groupby("Year Month", as_index=False)
         .agg(order_lines=("Sales", "size"),
              total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum"),
              late_rate=("Late Delivery Risk", "mean")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("Year Month").reset_index(drop=True)


def year_summary(lines: pd.DataFrame, date: pd.DataFrame) -> pd.DataFrame:
    """Sales and late rate per calendar year."""
    merged = lines.merge(date[["Date Key", "Year"]], left_on="Order Date Key",
                         right_on="Date Key", how="left")
    g = (merged.groupby("Year", as_index=False)
         .agg(order_lines=("Sales", "size"),
              total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum"),
              late_rate=("Late Delivery Risk", "mean")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.sort_values("Year").reset_index(drop=True)


def delivery_status_mix(lines: pd.DataFrame) -> pd.DataFrame:
    """Line counts per carrier delivery status, biggest first."""
    g = (lines.groupby("Delivery Status", as_index=False)
         .agg(order_lines=("Late Delivery Risk", "size")))
    g["share"] = g["order_lines"] / g["order_lines"].sum()
    return g.sort_values("order_lines", ascending=False).reset_index(drop=True)


def profit_distribution(lines: pd.DataFrame) -> dict[str, float]:
    """How much profit comes from winners vs losers."""
    losing = lines["Profit"] < 0
    return {
        "loss_lines": int(losing.sum()),
        "loss_line_share": float(losing.mean()),
        "loss_amount": float(lines.loc[losing, "Profit"].sum()),
        "gross_profit": float(lines.loc[~losing, "Profit"].sum()),
        "net_profit": float(lines["Profit"].sum()),
    }


def top_products(lines: pd.DataFrame, product: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Best products by profit, with their margin."""
    merged = lines.merge(product, on="Product Key", how="left")
    g = (merged.groupby(["Product Key", "Product", "Category", "Department"], as_index=False)
         .agg(order_lines=("Sales", "size"),
              total_sales=("Sales", "sum"),
              total_profit=("Profit", "sum")))
    g["profit_margin"] = g["total_profit"] / g["total_sales"]
    return g.nlargest(n, "total_profit").reset_index(drop=True)


def late_rate_spread(lines: pd.DataFrame, region: pd.DataFrame) -> dict[str, float]:
    """How flat the late rate is across markets (systemic vs local problem)."""
    m = market_summary(lines, region)
    return {"min": float(m["late_rate"].min()),
            "max": float(m["late_rate"].max()),
            "spread_pp": float((m["late_rate"].max() - m["late_rate"].min()) * 100)}
