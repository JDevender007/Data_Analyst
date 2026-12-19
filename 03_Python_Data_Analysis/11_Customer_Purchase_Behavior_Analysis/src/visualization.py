"""Chart generation (Matplotlib / Seaborn) for the behaviour analysis."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

NAVY = "#1F3864"
ACCENT = "#2F5597"
LIGHT = "#D9E2F3"

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def orders_per_customer_chart(orders_dist: pd.DataFrame) -> Path:
    data = orders_dist[orders_dist["orders"] <= 10]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=data, x="orders", y="customers", color=ACCENT, ax=ax)
    ax.set_title("Customers by number of orders")
    ax.set_xlabel("Orders per customer")
    ax.set_ylabel("Customers")
    ax.bar_label(ax.containers[0], fontsize=7)
    return _save(fig, "01_orders_per_customer.png")


def monthly_revenue_chart(monthly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(monthly["year_month"], monthly["revenue"], color=NAVY, linewidth=1.8)
    ax.fill_between(monthly["year_month"], monthly["revenue"], color=LIGHT, alpha=0.6)
    step = max(1, len(monthly) // 10)
    ax.set_xticks(monthly["year_month"][::step])
    ax.set_xticklabels(monthly["year_month"][::step], rotation=45, ha="right", fontsize=7)
    ax.set_title("Monthly revenue")
    ax.set_ylabel("Revenue (BRL)")
    return _save(fig, "02_monthly_revenue.png")


def top_states_chart(states: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=states, y="state", x="revenue", color=ACCENT, ax=ax)
    ax.set_title("Top 10 states by customer revenue")
    ax.set_xlabel("Revenue (BRL)")
    ax.set_ylabel("")
    return _save(fig, "03_top_states.png")


def category_chart(cats: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 4))
    sns.barplot(data=cats, y="main_category", x="revenue", color=NAVY, ax=ax)
    ax.set_title("Top 10 categories by revenue")
    ax.set_xlabel("Revenue (BRL)")
    ax.set_ylabel("")
    return _save(fig, "04_top_categories.png")


def segment_chart(segments: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=segments, x="customers", y="segment", color=ACCENT, ax=ax)
    ax.set_title("RFM customer segments")
    ax.set_xlabel("Customers")
    ax.set_ylabel("")
    ax.bar_label(ax.containers[0], fontsize=8)
    return _save(fig, "05_rfm_segments.png")


def monetary_distribution_chart(customers: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.histplot(customers["monetary"], bins=60, color=ACCENT, ax=ax)
    ax.set_xlim(0, customers["monetary"].quantile(0.99))
    ax.set_title("Customer lifetime value distribution (99th pct capped)")
    ax.set_xlabel("Monetary value (BRL)")
    return _save(fig, "06_monetary_distribution.png")


def rfm_heatmap_chart(rfm: pd.DataFrame) -> Path:
    matrix = (rfm.pivot_table(index="r", columns="f", values="customer_unique_id", aggfunc="count")
              .reindex(index=range(5, 0, -1), columns=range(1, 6)))
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(matrix, annot=True, fmt=".0f", cmap="Blues", ax=ax)
    ax.set_title("RFM grid: Recency (rows) x Frequency (columns)")
    ax.set_xlabel("Frequency score")
    ax.set_ylabel("Recency score")
    return _save(fig, "07_rfm_heatmap.png")


def make_all(orders, customers, rfm, tables) -> list[Path]:
    return [
        orders_per_customer_chart(tables["orders_dist"]),
        monthly_revenue_chart(tables["monthly"]),
        top_states_chart(tables["states"]),
        category_chart(tables["categories"]),
        segment_chart(tables["segments"]),
        monetary_distribution_chart(customers),
        rfm_heatmap_chart(rfm),
    ]
