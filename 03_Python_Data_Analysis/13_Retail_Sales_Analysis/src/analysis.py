"""Retail sales analysis: trends, profitability, regions, discounts."""
import pandas as pd


def key_metrics(df: pd.DataFrame) -> dict:
    return {
        "orders": int(df["Order ID"].nunique()),
        "rows": int(len(df)),
        "customers": int(df["Customer ID"].nunique()),
        "sales": round(float(df["Sales"].sum()), 2),
        "profit": round(float(df["Profit"].sum()), 2),
        "margin_pct": round(100 * df["Profit"].sum() / df["Sales"].sum(), 2),
        "avg_discount_pct": round(100 * df["Discount"].mean(), 1),
        "loss_making_rows": int((df["Profit"] < 0).sum()),
        "loss_share_pct": round(100 * (df["Profit"] < 0).mean(), 1),
        "avg_ship_days": round(float(df["ship_days"].mean()), 1),
    }


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("year_month")
           .agg(orders=("Order ID", "nunique"), sales=("Sales", "sum"), profit=("Profit", "sum"))
           .reset_index())
    out["margin_pct"] = (100 * out["profit"] / out["sales"]).round(1)
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out


def category_performance(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Category")
           .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), quantity=("Quantity", "sum"))
           .reset_index())
    out["margin_pct"] = (100 * out["profit"] / out["sales"]).round(1)
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out.sort_values("sales", ascending=False)


def subcategory_profit(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Sub-Category")
           .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
           .reset_index())
    out["margin_pct"] = (100 * out["profit"] / out["sales"]).round(1)
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out.sort_values("profit")


def region_performance(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Region")
           .agg(orders=("Order ID", "nunique"), sales=("Sales", "sum"), profit=("Profit", "sum"))
           .reset_index())
    out["margin_pct"] = (100 * out["profit"] / out["sales"]).round(1)
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out.sort_values("sales", ascending=False)


def discount_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Margin by discount band - does discounting pay?"""
    bins = [-0.01, 0.0, 0.2, 0.4, 1.0]
    labels = ["0%", "1-20%", "21-40%", "41%+"]
    d = df.assign(discount_band=pd.cut(df["Discount"], bins=bins, labels=labels))
    out = (d.groupby("discount_band", observed=True)
           .agg(rows=("Sales", "count"), sales=("Sales", "sum"), profit=("Profit", "sum"))
           .reset_index())
    out["margin_pct"] = (100 * out["profit"] / out["sales"]).round(1)
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = (df.groupby("Product Name")
           .agg(sales=("Sales", "sum"), profit=("Profit", "sum"), units=("Quantity", "sum"))
           .sort_values("sales", ascending=False).head(n).reset_index())
    out[["sales", "profit"]] = out[["sales", "profit"]].round(2)
    return out


def segment_mix(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Segment")
           .agg(orders=("Order ID", "nunique"), sales=("Sales", "sum"))
           .reset_index())
    out["share_pct"] = (100 * out["sales"] / out["sales"].sum()).round(1)
    out["sales"] = out["sales"].round(2)
    return out.sort_values("sales", ascending=False)


def ship_mode_profile(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Ship Mode")
           .agg(orders=("Order ID", "nunique"), avg_days=("ship_days", "mean"))
           .reset_index())
    out["avg_days"] = out["avg_days"].round(1)
    return out.sort_values("avg_days")
