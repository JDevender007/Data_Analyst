"""Visual deliverables for the Power BI project.

The dashboard itself lives in ``ExecutiveSales.Report`` (PBIR). These charts
document the project outside Power BI: the report layout preview, the semantic
model star-schema diagram, and the annual sales trend behind the KPI cards.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from src.model_validator import CANVAS_HEIGHT, CANVAS_WIDTH, Relationship, Table, Visual

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "outputs" / "charts"


def layout_preview(page_name: str, visuals: list[Visual], path: Path | None = None) -> Path:
    """Render the 1280x720 report canvas with every visual's footprint."""
    path = path or CHARTS / "dashboard_layout.png"
    fig, ax = plt.subplots(figsize=(14, 7.9))
    ax.set_xlim(0, CANVAS_WIDTH)
    ax.set_ylim(CANVAS_HEIGHT, 0)
    ax.set_aspect("equal")
    ax.set_facecolor("#F5F6F8")
    ax.set_title(f"Power BI report layout - {page_name} (1280x720)",
                 fontsize=14, fontweight="bold", pad=12)

    colors = {
        "textbox": "#6B7280", "card": "#2563EB", "lineChart": "#16A34A",
        "clusteredBarChart": "#EA580C", "tableEx": "#7C3AED",
        "donutChart": "#DB2777", "slicer": "#0891B2",
    }
    for v in visuals:
        color = colors.get(v.visual_type, "#64748B")
        box = FancyBboxPatch((v.x + 4, v.y + 4), v.width - 8, v.height - 8,
                             boxstyle="round,pad=2,rounding_size=6",
                             linewidth=1.6, edgecolor=color,
                             facecolor=color + "22", zorder=2)
        ax.add_patch(box)
        label = f"{v.name}\n{v.visual_type} ({len(v.bindings)} fields)"
        ax.text(v.x + v.width / 2, v.y + v.height / 2, label,
                ha="center", va="center", fontsize=8.5, color="#111827", zorder=3)

    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#9CA3AF")
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def erd_diagram(tables: dict[str, Table], relationships: list[Relationship],
                path: Path | None = None) -> Path:
    """Star-schema diagram: Orders fact in the centre, dimensions around it."""
    path = path or CHARTS / "semantic_model_erd.png"
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("ExecutiveSales semantic model - star schema",
                 fontsize=14, fontweight="bold", pad=12)

    order = ["Orders", "Date", "Customer", "Product"]
    positions = {"Orders": (38, 30), "Date": (4, 72), "Customer": (70, 72), "Product": (70, 8)}
    fact = tables["Orders"]

    def draw_box(name: str, table: Table, x: float, y: float, width: float, height: float,
                 header: str) -> None:
        ax.add_patch(FancyBboxPatch((x, y), width, height,
                                    boxstyle="round,pad=1,rounding_size=1.5",
                                    linewidth=1.4, edgecolor="#334155",
                                    facecolor="#FFFFFF", zorder=2))
        ax.add_patch(FancyBboxPatch((x, y + height - 7), width, 7,
                                    boxstyle="round,pad=1,rounding_size=1.5",
                                    linewidth=1.4, edgecolor="#334155",
                                    facecolor=header, zorder=3))
        ax.text(x + width / 2, y + height - 3.5, f"{name}  ({len(table.columns)} cols, "
                                                 f"{len(table.measures)} measures)",
                ha="center", va="center", fontsize=9.5, color="white",
                fontweight="bold", zorder=4)
        lines = [c.name + (" *" if c.is_key else "") for c in table.columns]
        if table.measures:
            lines.append("--- measures ---")
            lines += [m.name for m in table.measures]
        for idx, line in enumerate(lines[:18]):
            weight = "bold" if line.startswith("---") else "normal"
            ax.text(x + 2.5, y + height - 12 - idx * 3.1, line,
                    fontsize=7.6, family="monospace", color="#0F172A",
                    fontweight=weight, zorder=4)

    draw_box("Orders", fact, 34, 6, 32, 58, "#1D4ED8")

    for name in order[1:]:
        table = tables[name]
        x, y = positions[name]
        height = max(24, 9 + 3.1 * (len(table.columns) + len(table.measures) + 1))
        draw_box(name, table, x, y, 24, height, "#0F766E")

    anchors = {"Date": (16, positions["Date"][1] + 12),
               "Customer": (70, positions["Customer"][1] + 12),
               "Product": (70, positions["Product"][1] + 12)}
    for rel in relationships:
        tx, ty = anchors[rel.to_table]
        arrow = FancyArrowPatch((tx, ty), (50, 40),
                                arrowstyle="-|>", mutation_scale=14,
                                linewidth=1.5, color="#64748B",
                                linestyle="--", zorder=1)
        ax.add_patch(arrow)
        ax.text((tx + 50) / 2, (ty + 40) / 2 + 2,
                f"{rel.from_column}\n-> {rel.to_column}",
                fontsize=7.4, ha="center", color="#475569",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9),
                zorder=5)

    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def annual_sales_chart(year_kpis, path: Path | None = None) -> Path:
    """Annual sales bars with profit margin line - the story behind the KPIs."""
    path = path or CHARTS / "annual_sales_margin.png"
    fig, ax1 = plt.subplots(figsize=(10, 5.5))
    years = [str(int(y)) for y in year_kpis["year"]]
    sales = year_kpis["total_sales"]
    bars = ax1.bar(years, sales, color="#2563EB", width=0.6, label="Sales")
    ax1.set_ylabel("Sales (USD)", color="#2563EB")
    ax1.tick_params(axis="y", labelcolor="#2563EB")
    ax1.set_title("Annual sales and profit margin - Sample Superstore 2014-2017",
                  fontsize=13, fontweight="bold")
    for bar, value in zip(bars, sales):
        ax1.text(bar.get_x() + bar.get_width() / 2, value, f"${value:,.0f}",
                 ha="center", va="bottom", fontsize=9, color="#1E3A8A")

    ax2 = ax1.twinx()
    margin = year_kpis["profit_margin_pct"] * 100
    ax2.plot(years, margin, color="#DC2626", marker="o", linewidth=2.2,
             label="Profit margin")
    ax2.set_ylabel("Profit margin (%)", color="#DC2626")
    ax2.tick_params(axis="y", labelcolor="#DC2626")
    for i, value in enumerate(margin):
        ax2.annotate(f"{value:.1f}%", (years[i], value), textcoords="offset points",
                     xytext=(0, 9), ha="center", fontsize=9, color="#991B1B")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", frameon=False)
    ax1.grid(axis="y", linestyle=":", alpha=0.45)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path
