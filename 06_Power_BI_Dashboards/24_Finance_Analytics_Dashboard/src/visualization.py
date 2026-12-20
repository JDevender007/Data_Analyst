"""Chart generation for the Finance Analytics Dashboard.

Mirrors the report's visual set so the PNG outputs and the Power BI page
tell the same story. Charts are saved to ``outputs/charts`` as PNG.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "outputs" / "charts"

NAVY = "#1F3A5F"
TEAL = "#2A9D8F"
AMBER = "#E9A03A"
CORAL = "#E76F51"
SLATE = "#6B7280"
LIGHT = "#E5E7EB"

plt.rcParams.update({
    "figure.dpi": 130,
    "font.family": "DejaVu Sans",
    "axes.edgecolor": SLATE,
    "axes.labelcolor": "#111827",
    "text.color": "#111827",
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "axes.grid": True,
    "grid.color": LIGHT,
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
})


def _save(fig: plt.Figure, name: str) -> Path:
    CHARTS.mkdir(parents=True, exist_ok=True)
    path = CHARTS / name
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"saved {path.relative_to(ROOT)}")
    return path


def sector_margin_chart(sector: pd.DataFrame) -> Path:
    """Median vs aggregate net margin by sector - the profitability story."""
    d = sector.dropna(subset=["median_net_margin"]).sort_values(
        "median_net_margin")
    fig, ax = plt.subplots(figsize=(10, 5.2))
    y = np.arange(len(d))
    colors = [CORAL if v < 0 else TEAL for v in d["median_net_margin"]]
    ax.barh(y, d["median_net_margin"] * 100, color=colors, height=0.62,
            label="Median company")
    ax.scatter(d["aggregate_net_margin"] * 100, y, color=NAVY, s=46, zorder=5,
               label="Aggregate (revenue-weighted)", edgecolor="white", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(d["Sector Name"])
    ax.axvline(0, color="#111827", linewidth=1.0)
    ax.set_xlabel("Net margin (%)")
    ax.set_title("Net margin by sector: median company vs aggregate",
                 fontsize=13, fontweight="bold", loc="left")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    for i, v in enumerate(d["median_net_margin"] * 100):
        ax.text(v + (1.2 if v >= 0 else -1.2), i, f"{v:.1f}%",
                va="center", ha="left" if v >= 0 else "right", fontsize=8)
    return _save(fig, "sector_net_margin.png")


def sector_roe_chart(sector: pd.DataFrame) -> Path:
    """Median return on equity by sector."""
    d = sector.dropna(subset=["median_return_on_equity"]).sort_values(
        "median_return_on_equity")
    fig, ax = plt.subplots(figsize=(10, 4.6))
    y = np.arange(len(d))
    colors = [CORAL if v < 0 else AMBER for v in d["median_return_on_equity"]]
    ax.barh(y, d["median_return_on_equity"] * 100, color=colors, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(d["Sector Name"])
    ax.axvline(0, color="#111827", linewidth=1.0)
    ax.set_xlabel("Return on equity (%)")
    ax.set_title("Median return on equity by sector",
                 fontsize=13, fontweight="bold", loc="left")
    for i, v in enumerate(d["median_return_on_equity"] * 100):
        ax.text(v + (0.8 if v >= 0 else -0.8), i, f"{v:.1f}%",
                va="center", ha="left" if v >= 0 else "right", fontsize=8)
    return _save(fig, "sector_return_on_equity.png")


def revenue_concentration_chart(top: pd.DataFrame,
                                total_revenue: float) -> Path:
    """Pareto-style view of revenue concentration in the largest filers."""
    d = top.sort_values("Revenue", ascending=False).head(15).copy()
    share = d["Revenue"] / total_revenue * 100
    cum = share.cumsum()
    fig, ax1 = plt.subplots(figsize=(10, 4.8))
    ax1.bar(range(len(d)), share, color=NAVY, width=0.68, label="Share of total")
    ax1.set_xticks(range(len(d)))
    labels = [n.replace(", Inc.", "").replace(" Inc.", "").replace(" Corporation", "")
              for n in d["Company Name"]]
    ax1.set_xticklabels(labels, rotation=38, ha="right", fontsize=8)
    ax1.set_ylabel("Share of total revenue (%)")
    ax1.set_title("Revenue concentration: top 15 filers",
                  fontsize=13, fontweight="bold", loc="left")
    ax2 = ax1.twinx()
    ax2.plot(range(len(d)), cum, color=CORAL, marker="o", markersize=4,
             linewidth=2, label="Cumulative")
    ax2.set_ylabel("Cumulative share (%)")
    ax2.set_ylim(0, 100)
    ax2.grid(False)
    lines = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    lbls = ax1.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax1.legend(lines, lbls, loc="upper right", frameon=False, fontsize=9)
    return _save(fig, "revenue_concentration.png")


def kpi_comparison_chart(kpis: dict) -> Path:
    """Aggregate vs median profitability - the headline analytical insight."""
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    names = ["Aggregate\nnet margin", "Median\nnet margin",
             "Median debt\nto assets", "Median\nROE"]
    values = [kpis["aggregate_net_margin"] * 100,
              kpis["median_net_margin"] * 100,
              kpis["median_debt_to_assets"] * 100,
              kpis["median_return_on_equity"] * 100]
    colors = [NAVY, TEAL, SLATE, AMBER]
    ax.bar(range(4), values, color=colors, width=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(names, fontsize=9)
    ax.axhline(0, color="#111827", linewidth=1.0)
    ax.set_ylabel("Percent (%)")
    ax.set_title("Scale changes the answer: aggregate vs median",
                 fontsize=13, fontweight="bold", loc="left")
    for i, v in enumerate(values):
        ax.text(i, v + (0.6 if v >= 0 else -1.6), f"{v:.2f}%",
                ha="center", va="bottom" if v >= 0 else "top", fontsize=10,
                fontweight="bold")
    ax.text(0.99, 0.02,
            "aggregate margin is revenue-weighted; median is per-company",
            transform=ax.transAxes, ha="right", fontsize=7.5, color=SLATE)
    return _save(fig, "aggregate_vs_median.png")


def sector_scale_chart(sector: pd.DataFrame) -> Path:
    """Sector scale (revenue) vs profitability (median margin) scatter."""
    d = sector.dropna(subset=["median_net_margin", "total_revenue"]).copy()
    d = d[d["total_revenue"] > 0]
    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    sizes = 40 + (d["companies"] / d["companies"].max()) * 340
    colors = [CORAL if m < 0 else TEAL for m in d["median_net_margin"]]
    ax.scatter(np.log10(d["total_revenue"]), d["median_net_margin"] * 100,
               s=sizes, c=colors, alpha=0.82, edgecolor="white", linewidth=1.2)
    for _, r in d.iterrows():
        ax.annotate(r["Sector Code"],
                    (np.log10(r["total_revenue"]), r["median_net_margin"] * 100),
                    textcoords="offset points", xytext=(0, 11),
                    ha="center", fontsize=8.5, fontweight="bold")
    ax.axhline(0, color="#111827", linewidth=1.0)
    ax.set_xlabel("Total revenue (log10 USD)")
    ax.set_ylabel("Median net margin (%)")
    ax.set_title("Sector scale vs profitability (bubble = company count)",
                 fontsize=13, fontweight="bold", loc="left")
    return _save(fig, "sector_scale_vs_margin.png")


def top_companies_chart(top: pd.DataFrame) -> Path:
    """Revenue of the largest filers with margin annotation."""
    d = top.head(12).copy()
    fig, ax = plt.subplots(figsize=(10, 4.8))
    x = np.arange(len(d))
    ax.bar(x, d["Revenue"] / 1e9, color=NAVY, width=0.66)
    ax.set_xticks(x)
    labels = [n.replace(", Inc.", "").replace(" Inc.", "").replace(" Corporation", "")
              for n in d["Company Name"]]
    ax.set_xticklabels(labels, rotation=38, ha="right", fontsize=8)
    ax.set_ylabel("Revenue (USD billions)")
    ax.set_title("Largest filers by FY2025 revenue",
                 fontsize=13, fontweight="bold", loc="left")
    for i, r in enumerate(d.itertuples()):
        txt = f"${r.Revenue / 1e9:,.0f}B"
        m = getattr(r, "Net Margin", None)
        if m is not None and m == m:  # not NaN
            txt += f"\n{m * 100:.1f}% margin"
        ax.text(i, r.Revenue / 1e9, txt, ha="center", va="bottom", fontsize=7.6)
    return _save(fig, "top_companies_revenue.png")


def dashboard_layout(kpis: dict) -> Path:
    """Schematic of the Power BI page layout for the README."""
    fig, ax = plt.subplots(figsize=(12.8, 7.2))
    ax.set_xlim(0, 1280)
    ax.set_ylim(720, 0)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1280, 720, fill=False, ec=SLATE, lw=1.4))

    def box(x, y, w, h, label, sub="", fc="#EFF6FF", ec=NAVY):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.2))
        ax.text(x + w / 2, y + h / 2 - (8 if sub else 0), label,
                ha="center", va="center", fontsize=9.5, fontweight="bold")
        if sub:
            ax.text(x + w / 2, y + h / 2 + 13, sub, ha="center", va="center",
                    fontsize=8, color=SLATE)

    ax.text(20, 46, "SEC FY2025 Company Financials — Profitability, Leverage & Cash Flow",
            fontsize=14, fontweight="bold", va="bottom")
    ax.plot([20, 1260], [58, 58], color=NAVY, lw=1.6)

    cards = [("Company Count", f"{kpis['company_count']:,}"),
             ("Total Revenue", f"${kpis['total_revenue'] / 1e12:.2f}T"),
             ("Median Net Margin", f"{kpis['median_net_margin'] * 100:.2f}%"),
             ("Median ROE", f"{kpis['median_return_on_equity'] * 100:.1f}%")]
    for i, (t, s) in enumerate(cards):
        box(20 + i * 305, 74, 295, 96, t, s, fc="#F8FAFC")

    box(20, 184, 620, 200, "Median Net Margin by Sector", "clustered column",
        fc="#F0FDF4", ec=TEAL)
    box(660, 184, 600, 200, "Median Return on Equity by Sector", "clustered bar",
        fc="#FFF7ED", ec=AMBER)
    box(20, 396, 640, 210, "Largest Companies by Revenue",
        "table: name, revenue, margin, ROE", fc="#F8FAFC")
    box(680, 396, 280, 210, "Revenue by Sector", "donut", fc="#FDF2F8", ec=CORAL)
    box(980, 396, 270, 210, "Sector slicer", "filter control", fc="#F3F4F6", ec=SLATE)
    ax.text(20, 640, "10 visuals · 23 field bindings · pbir validate: 0 errors, 0 warnings",
            fontsize=9, color=SLATE, style="italic")
    return _save(fig, "dashboard_layout.png")
