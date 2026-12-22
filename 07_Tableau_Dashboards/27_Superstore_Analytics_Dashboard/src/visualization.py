"""Charts for the Superstore analysis (matplotlib, non-interactive backend)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from . import analysis  # noqa: E402

NAVY = "#1F3A5F"
TEAL = "#2A9D8F"
CORAL = "#E76F51"
AMBER = "#E9A03A"
GREY = "#6B7280"


def _save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"chart -> {path.name}")


def chart_sales_by_category(df: pd.DataFrame, path: Path) -> None:
    d = analysis.sales_by_category(df)
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    ax.bar(range(len(d)), d["total_sales"] / 1e3, color=[NAVY, TEAL, AMBER], width=0.58)
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{c}\n(margin {m:.1%})" for c, m in zip(d["Category"], d["profit_margin"])],
                       fontsize=9)
    ax.set_ylabel("Sales (USD thousands)")
    ax.set_title("Sales by category - Furniture sells well but barely earns", fontweight="bold", loc="left")
    for i, v in enumerate(d["total_sales"] / 1e3):
        ax.text(i, v + 8, f"${v:,.0f}k", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, (d["total_sales"] / 1e3).max() * 1.16)
    _save(fig, path)


def chart_profit_by_region(df: pd.DataFrame, path: Path) -> None:
    d = analysis.profit_by_region(df)
    fig, ax = plt.subplots(figsize=(8.6, 3.8))
    ax.bar(range(len(d)), d["total_profit"] / 1e3, color=TEAL, width=0.58)
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{r}\n(margin {m:.1%})" for r, m in zip(d["Region"], d["profit_margin"])],
                       fontsize=9)
    ax.set_ylabel("Profit (USD thousands)")
    ax.set_title("Profit by region", fontweight="bold", loc="left")
    for i, v in enumerate(d["total_profit"] / 1e3):
        ax.text(i, v + 2.5, f"${v:,.0f}k", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, (d["total_profit"] / 1e3).max() * 1.16)
    _save(fig, path)


def chart_sales_by_segment(df: pd.DataFrame, path: Path) -> None:
    d = analysis.sales_by_segment(df)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.pie(d["total_sales"], labels=[f"{s}\n{v / 1e3:,.0f}k" for s, v in
                                    zip(d["Segment"], d["total_sales"])],
           colors=[NAVY, TEAL, AMBER], autopct="%1.1f%%",
           textprops={"fontsize": 9}, wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax.set_title("Sales by segment", fontweight="bold", loc="left")
    _save(fig, path)


def chart_monthly_sales(df: pd.DataFrame, path: Path) -> None:
    d = analysis.monthly_sales(df)
    fig, ax = plt.subplots(figsize=(10.5, 3.8))
    ax.plot(d["Order Month"], d["total_sales"] / 1e3, color=NAVY, lw=1.5)
    ax.fill_between(d["Order Month"], d["total_sales"] / 1e3, color=NAVY, alpha=0.08)
    ax.plot(d["Order Month"], d["total_profit"] / 1e3, color=TEAL, lw=1.3)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_ylabel("USD thousands")
    ax.set_title("Monthly sales (navy) and profit (teal), 2014-2017",
                 fontweight="bold", loc="left")
    ax.grid(axis="y", alpha=0.3)
    _save(fig, path)


def chart_profit_by_subcategory(df: pd.DataFrame, path: Path) -> None:
    d = analysis.profit_by_subcategory(df)
    fig, ax = plt.subplots(figsize=(9.0, 5.2))
    y = np.arange(len(d))
    colors = [CORAL if p < 0 else TEAL for p in d["total_profit"]]
    ax.barh(y, d["total_profit"] / 1e3, color=colors, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(d["Sub-Category"], fontsize=8.5)
    ax.axvline(0, color="#111827", lw=1)
    ax.set_xlabel("Profit (USD thousands)")
    ax.set_title("Profit by sub-category - Tables, Bookcases and Supplies lose money",
                 fontweight="bold", loc="left")
    _save(fig, path)


def chart_discount_vs_profit(df: pd.DataFrame, path: Path) -> None:
    d = analysis.discount_bands(df)
    fig, ax1 = plt.subplots(figsize=(9.0, 4.0))
    x = np.arange(len(d))
    ax1.bar(x, d["profit_margin"] * 100, color=[TEAL if m >= 0 else CORAL for m in d["profit_margin"]],
            width=0.6)
    ax1.axhline(0, color="#111827", lw=1)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{b}\n({n:,} lines)" for b, n in zip(d["band"], d["order_lines"])], fontsize=8)
    ax1.set_ylabel("Profit margin (%)")
    ax1.set_title("Discounts above 20% turn profit negative", fontweight="bold", loc="left")
    ax2 = ax1.twinx()
    ax2.plot(x, d["loss_share"] * 100, color=NAVY, marker="o", lw=2, markersize=5)
    ax2.set_ylabel("Share of loss-making lines (%)", color=NAVY)
    ax2.set_ylim(0, 105)
    ax2.grid(False)
    _save(fig, path)


def chart_top_customers(df: pd.DataFrame, path: Path) -> None:
    d = analysis.top_customers(df, n=10).sort_values("total_sales")
    fig, ax = plt.subplots(figsize=(8.8, 4.0))
    y = np.arange(len(d))
    ax.barh(y, d["total_sales"] / 1e3, color=NAVY, height=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels(d["Customer Name"], fontsize=8.5)
    ax.set_xlabel("Sales (USD thousands)")
    ax.set_title("Top 10 customers by sales", fontweight="bold", loc="left")
    _save(fig, path)


def chart_dashboard_layout(path: Path) -> None:
    """Mock of the Tableau dashboard layout so it can be reviewed without Tableau."""
    boxes = [
        ("Title: Superstore Overview", 0, 0, 1280, 64, GREY),
        ("Sales by Category", 0, 64, 640, 304, TEAL),
        ("Profit by Region", 640, 64, 640, 304, TEAL),
        ("Sales Trend by Month", 0, 368, 832, 272, NAVY),
        ("Sales by Segment", 832, 368, 448, 272, AMBER),
        ("Profit by Sub-Category", 0, 640, 1280, 160, CORAL),
    ]
    fig, ax = plt.subplots(figsize=(12.8, 8.0))
    ax.set_xlim(0, 1280)
    ax.set_ylim(800, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    for label, x, y, w, h, color in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, alpha=0.16,
                                  edgecolor=color, lw=1.4))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=10, color="#111827", fontweight="bold")
    ax.set_title("Superstore Overview - Tableau dashboard layout (1280x800), 5 sheets",
                 fontweight="bold", loc="left", fontsize=12)
    _save(fig, path)


def build_all_charts(df: pd.DataFrame, out_dir: Path) -> list[Path]:
    """Generate every project chart into `out_dir` and return the paths."""
    out_dir = Path(out_dir)
    jobs = [
        ("sales_by_category.png", lambda p: chart_sales_by_category(df, p)),
        ("profit_by_region.png", lambda p: chart_profit_by_region(df, p)),
        ("sales_by_segment.png", lambda p: chart_sales_by_segment(df, p)),
        ("monthly_sales.png", lambda p: chart_monthly_sales(df, p)),
        ("profit_by_subcategory.png", lambda p: chart_profit_by_subcategory(df, p)),
        ("discount_vs_profit.png", lambda p: chart_discount_vs_profit(df, p)),
        ("top_customers.png", lambda p: chart_top_customers(df, p)),
        ("dashboard_layout.png", chart_dashboard_layout),
    ]
    paths: list[Path] = []
    for name, job in jobs:
        target = out_dir / name
        job(target)
        paths.append(target)
    return paths
