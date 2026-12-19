"""E-commerce behaviour analysis on the invoice extract."""
import pandas as pd


def order_trends(invoices: pd.DataFrame) -> pd.DataFrame:
    """Monthly orders, revenue and average order value (true year-month axis)."""
    out = (invoices.groupby("year_month", as_index=False)
           .agg(orders=("invoice", "nunique"),
                revenue=("revenue", "sum"),
                units=("units", "sum"))
           .sort_values("year_month"))
    out["avg_order_value"] = (out["revenue"] / out["orders"]).round(2)
    out["revenue"] = out["revenue"].round(2)
    return out.rename(columns={"year_month": "month"}).reset_index(drop=True)


def country_performance(invoices: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    out = (invoices.groupby("country", as_index=False)
           .agg(orders=("invoice", "nunique"),
                revenue=("revenue", "sum"),
                customers=("customer_id", "nunique"))
           .sort_values("revenue", ascending=False).head(n))
    out["revenue"] = out["revenue"].round(2)
    return out.reset_index(drop=True)


def country_share(invoices: pd.DataFrame, top: int = 5) -> pd.DataFrame:
    total = invoices["revenue"].sum()
    grouped = invoices.groupby("country")["revenue"].sum().sort_values(ascending=False)
    head = grouped.head(top).reset_index()
    head.columns = ["country", "revenue"]
    others = grouped.iloc[top:].sum()
    if others > 0:
        head = pd.concat([head, pd.DataFrame([{"country": "Other countries", "revenue": others}])])
    head["share_pct"] = (100 * head["revenue"] / total).round(2)
    head["revenue"] = head["revenue"].round(2)
    return head.reset_index(drop=True)


def weekday_pattern(invoices: pd.DataFrame) -> pd.DataFrame:
    order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    out = (invoices.groupby("weekday", as_index=False)
           .agg(orders=("invoice", "nunique"), revenue=("revenue", "sum"))
           .assign(weekday=lambda d: pd.Categorical(d["weekday"], categories=order, ordered=True))
           .sort_values("weekday"))
    out["revenue"] = out["revenue"].round(2)
    return out.reset_index(drop=True)


def order_value_distribution(invoices: pd.DataFrame) -> pd.DataFrame:
    """Histogram bins of invoice value."""
    bins = [0, 50, 100, 200, 500, 1000, 5000, float("inf")]
    labels = ["0-50", "50-100", "100-200", "200-500", "500-1k", "1k-5k", "5k+"]
    cut = pd.cut(invoices["revenue"], bins=bins, labels=labels)
    out = cut.value_counts().sort_index().rename_axis("value_band").reset_index(name="invoices")
    return out


def product_summary(products: pd.DataFrame) -> dict:
    total = products["revenue"].sum()
    return {
        "products": int(len(products)),
        "top_product": products.sort_values("revenue", ascending=False).iloc[0]["description"],
        "top_product_revenue": round(float(products["revenue"].max()), 2),
        "top5_share_pct": round(100 * products.nlargest(5, "revenue")["revenue"].sum() / total, 2),
    }


def key_metrics(invoices: pd.DataFrame) -> dict:
    return {
        "invoices": int(invoices["invoice"].nunique()),
        "customers": int(invoices["customer_id"].nunique()),
        "countries": int(invoices["country"].nunique()),
        "revenue": round(float(invoices["revenue"].sum()), 2),
        "units": int(invoices["units"].sum()),
        "avg_order_value": round(float(invoices["revenue"].mean()), 2),
        "median_order_value": round(float(invoices["revenue"].median()), 2),
        "months": int(invoices["year_month"].nunique()),
    }
