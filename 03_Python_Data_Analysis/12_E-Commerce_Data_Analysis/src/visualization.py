"""Interactive Plotly figures, saved as standalone HTML files."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

NAVY = "#1F3864"
ACCENT = "#2F5597"

pio.templates["portfolio"] = go.layout.Template(
    layout=go.Layout(
        font=dict(family="Segoe UI, Arial", size=12),
        title=dict(font=dict(size=15, color=NAVY), x=0.02),
        colorway=[NAVY, ACCENT, "#8FAADC", "#B4C7E7", "#D9E2F3"],
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="#E7E6E6"),
    )
)
pio.templates.default = "portfolio"


def _save(fig: go.Figure, name: str, height: int = 420) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig.update_layout(height=height, margin=dict(l=60, r=20, t=60, b=50))
    path = CHART_DIR / name
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def revenue_trend(monthly: pd.DataFrame) -> Path:
    fig = px.line(monthly, x="month", y="revenue", markers=True,
                  title="Monthly revenue", labels={"month": "", "revenue": "Revenue (GBP)"})
    fig.update_traces(line_color=NAVY, line_width=2.2)
    return _save(fig, "01_monthly_revenue.html")


def orders_trend(monthly: pd.DataFrame) -> Path:
    fig = px.bar(monthly, x="month", y="orders", title="Monthly invoices",
                 labels={"month": "", "orders": "Invoices"})
    fig.update_traces(marker_color=ACCENT)
    return _save(fig, "02_monthly_orders.html")


def aov_trend(monthly: pd.DataFrame) -> Path:
    fig = px.line(monthly, x="month", y="avg_order_value", markers=True,
                  title="Average order value by month",
                  labels={"month": "", "avg_order_value": "Avg order value (GBP)"})
    fig.update_traces(line_color=ACCENT, line_width=2)
    return _save(fig, "03_avg_order_value.html")


def countries(top: pd.DataFrame) -> Path:
    fig = px.bar(top.sort_values("revenue"), x="revenue", y="country", orientation="h",
                 title="Top 10 countries by revenue",
                 labels={"revenue": "Revenue (GBP)", "country": ""})
    fig.update_traces(marker_color=NAVY)
    return _save(fig, "04_top_countries.html")


def country_share(share: pd.DataFrame) -> Path:
    fig = px.pie(share, names="country", values="revenue", hole=0.45,
                 title="Revenue share by country")
    fig.update_traces(textinfo="percent+label")
    return _save(fig, "05_country_share.html")


def weekday(pattern: pd.DataFrame) -> Path:
    fig = px.bar(pattern, x="weekday", y="revenue", title="Revenue by weekday",
                 labels={"weekday": "", "revenue": "Revenue (GBP)"})
    fig.update_traces(marker_color=ACCENT)
    return _save(fig, "06_weekday_revenue.html")


def order_values(dist: pd.DataFrame) -> Path:
    fig = px.bar(dist, x="value_band", y="invoices", title="Invoice value distribution",
                 labels={"value_band": "Invoice value (GBP)", "invoices": "Invoices"})
    fig.update_traces(marker_color=NAVY)
    return _save(fig, "07_order_value_distribution.html")


def products(top_products: pd.DataFrame) -> Path:
    data = top_products.sort_values("revenue", ascending=False).head(10).sort_values("revenue")
    fig = px.bar(data, x="revenue", y="description", orientation="h",
                 title="Top 10 products by revenue",
                 labels={"revenue": "Revenue (GBP)", "description": ""})
    fig.update_traces(marker_color=ACCENT)
    return _save(fig, "08_top_products.html", height=460)


def make_all(tables: dict) -> list[Path]:
    return [
        revenue_trend(tables["monthly"]),
        orders_trend(tables["monthly"]),
        aov_trend(tables["monthly"]),
        countries(tables["countries"]),
        country_share(tables["share"]),
        weekday(tables["weekday"]),
        order_values(tables["values"]),
        products(tables["products"]),
    ]
