"""Static chart generation with Matplotlib / Seaborn."""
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
GREEN = "#548235"
RED = "#C00000"

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def monthly_trend(monthly: pd.DataFrame) -> Path:
    fig, ax1 = plt.subplots(figsize=(9, 3.8))
    ax1.plot(monthly["year_month"], monthly["sales"], color=NAVY, linewidth=1.8, label="Sales")
    ax1.set_ylabel("Sales", color=NAVY)
    ax2 = ax1.twinx()
    ax2.plot(monthly["year_month"], monthly["profit"], color=GREEN, linewidth=1.6, label="Profit")
    ax2.set_ylabel("Profit", color=GREEN)
    step = max(1, len(monthly) // 10)
    ax1.set_xticks(monthly["year_month"][::step])
    ax1.set_xticklabels(monthly["year_month"][::step], rotation=45, ha="right", fontsize=7)
    ax1.set_title("Monthly sales and profit")
    return _save(fig, "01_monthly_sales_profit.png")


def category(cats: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    plot = cats.melt(id_vars="Category", value_vars=["sales", "profit"])
    sns.barplot(data=plot, x="Category", y="value", hue="variable", ax=ax,
                palette=[ACCENT, GREEN])
    ax.set_title("Sales and profit by category")
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.legend(title="")
    return _save(fig, "02_category_sales_profit.png")


def subcategory(subcats: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    colors = [RED if v < 0 else ACCENT for v in subcats["profit"]]
    sns.barplot(data=subcats, y="Sub-Category", x="profit", ax=ax, palette=colors, hue="Sub-Category", legend=False)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title("Profit by sub-category (red = loss)")
    ax.set_xlabel("Profit")
    ax.set_ylabel("")
    return _save(fig, "03_subcategory_profit.png")


def region(regions: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=regions, x="Region", y="sales", color=ACCENT, ax=ax)
    ax.set_title("Sales by region")
    ax.set_xlabel("")
    ax.set_ylabel("Sales")
    ax.bar_label(ax.containers[0], fmt="%.0f", fontsize=7)
    return _save(fig, "04_region_sales.png")


def discount(disc: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=disc, x="discount_band", y="margin_pct", color=ACCENT, ax=ax)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Profit margin by discount band")
    ax.set_xlabel("Discount")
    ax.set_ylabel("Margin %")
    ax.bar_label(ax.containers[0], fmt="%.1f", fontsize=8)
    return _save(fig, "05_discount_margin.png")


def top_products(products: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    data = products.sort_values("sales")
    labels = [p[:45] + ("…" if len(p) > 45 else "") for p in data["Product Name"]]
    ax.barh(labels, data["sales"], color=NAVY)
    ax.set_title("Top 10 products by sales")
    ax.set_xlabel("Sales")
    return _save(fig, "06_top_products.png")


def segments(seg: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.pie(seg["sales"], labels=seg["Segment"], autopct="%1.1f%%",
           colors=[NAVY, ACCENT, "#B4C7E7"], startangle=90)
    ax.set_title("Sales by customer segment")
    return _save(fig, "07_segment_mix.png")


def ship_days(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.4))
    sns.histplot(df["ship_days"], bins=range(0, int(df["ship_days"].max()) + 2), color=ACCENT, ax=ax)
    ax.set_title("Order-to-ship days distribution")
    ax.set_xlabel("Days")
    return _save(fig, "08_ship_days.png")


def make_all(tables: dict, df: pd.DataFrame) -> list[Path]:
    return [
        monthly_trend(tables["monthly"]),
        category(tables["categories"]),
        subcategory(tables["subcategories"]),
        region(tables["regions"]),
        discount(tables["discount"]),
        top_products(tables["products"]),
        segments(tables["segments"]),
        ship_days(df),
    ]
