"""Customer behaviour analysis: RFM, segments and summary tables."""
import numpy as np
import pandas as pd


def customer_table(orders: pd.DataFrame) -> pd.DataFrame:
    """One row per customer with frequency, monetary value, recency and first order."""
    snapshot = orders["purchase_ts"].max() + pd.Timedelta(days=1)
    cust = (
        orders.groupby("customer_unique_id")
        .agg(orders=("order_id", "nunique"),
             monetary=("order_value", "sum"),
             first_order=("purchase_ts", "min"),
             last_order=("purchase_ts", "max"),
             state=("customer_state", lambda s: s.mode().iat[0]),
             avg_review=("review_score", "mean"))
        .reset_index()
    )
    cust["recency_days"] = (snapshot - cust["last_order"]).dt.days
    cust["monetary"] = cust["monetary"].round(2)
    cust["avg_review"] = cust["avg_review"].round(2)
    return cust


def rfm_scores(customers: pd.DataFrame, quantiles: int = 5) -> pd.DataFrame:
    """Quintile R/F/M scores (1 = worst, 5 = best) and a segment label."""
    out = customers.copy()
    # recency: recent = high score, so rank descending days
    out["r"] = pd.qcut(out["recency_days"].rank(method="first"), quantiles, labels=range(quantiles, 0, -1)).astype(int)
    out["f"] = pd.qcut(out["orders"].rank(method="first"), quantiles, labels=range(1, quantiles + 1)).astype(int)
    out["m"] = pd.qcut(out["monetary"].rank(method="first"), quantiles, labels=range(1, quantiles + 1)).astype(int)
    out["rfm_code"] = out["r"].astype(str) + out["f"].astype(str) + out["m"].astype(str)

    def label(row):
        if row["r"] >= 4 and row["f"] >= 4:
            return "Champions"
        if row["r"] >= 4 and row["f"] >= 2:
            return "Loyal / promising"
        if row["r"] >= 4:
            return "New"
        if row["r"] == 3:
            return "Needs attention"
        if row["f"] >= 3:
            return "At risk (was valuable)"
        return "Hibernating"

    out["segment"] = out.apply(label, axis=1)
    return out


def orders_per_customer(customers: pd.DataFrame) -> pd.DataFrame:
    return (customers["orders"].value_counts().sort_index()
            .rename_axis("orders").reset_index(name="customers"))


def revenue_by_month(orders: pd.DataFrame) -> pd.DataFrame:
    out = (orders.groupby("year_month")
           .agg(orders=("order_id", "nunique"), revenue=("order_value", "sum"))
           .reset_index())
    out["revenue"] = out["revenue"].round(2)
    return out


def top_states(customers: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = (customers.groupby("state")
           .agg(customers=("customer_unique_id", "count"), revenue=("monetary", "sum"))
           .sort_values("revenue", ascending=False).head(n).reset_index())
    out["revenue"] = out["revenue"].round(2)
    return out


def category_revenue(orders: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = (orders.groupby("main_category")
           .agg(orders=("order_id", "nunique"), revenue=("order_value", "sum"))
           .sort_values("revenue", ascending=False).head(n).reset_index())
    out["revenue"] = out["revenue"].round(2)
    return out


def segment_summary(rfm: pd.DataFrame) -> pd.DataFrame:
    out = (rfm.groupby("segment")
           .agg(customers=("customer_unique_id", "count"),
                avg_monetary=("monetary", "mean"),
                avg_recency_days=("recency_days", "mean"))
           .sort_values("customers", ascending=False).reset_index())
    out["avg_monetary"] = out["avg_monetary"].round(2)
    out["avg_recency_days"] = out["avg_recency_days"].round(0)
    return out


def key_metrics(orders: pd.DataFrame, customers: pd.DataFrame) -> dict:
    repeat = (customers["orders"] > 1).sum()
    return {
        "orders": int(orders["order_id"].nunique()),
        "customers": int(len(customers)),
        "revenue": round(float(orders["order_value"].sum()), 2),
        "avg_order_value": round(float(orders["order_value"].mean()), 2),
        "repeat_customers": int(repeat),
        "repeat_rate_pct": round(100.0 * repeat / len(customers), 2),
        "avg_orders_per_customer": round(float(customers["orders"].mean()), 3),
        "avg_monetary": round(float(customers["monetary"].mean()), 2),
    }
