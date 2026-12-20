"""Visual deliverables for the Power BI project.

The dashboard itself lives in ``HRAnalytics.Report`` (PBIR). These charts
document the project outside Power BI: the report layout preview, the semantic
model diagram, and the attrition cuts behind the KPI cards.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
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
        "clusteredBarChart": "#EA580C", "clusteredColumnChart": "#EA580C",
        "tableEx": "#7C3AED", "donutChart": "#DB2777", "slicer": "#0891B2",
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
    """Model diagram: Employee grain in the centre, dimensions around it."""
    path = path or CHARTS / "semantic_model_erd.png"
    fig, ax = plt.subplots(figsize=(14, 8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.set_title("HRAnalytics semantic model - Employee grain with two dimensions",
                 fontsize=14, fontweight="bold", pad=12)

    positions = {"Department": (4, 66), "JobRole": (72, 66)}
    fact = tables["Employee"]

    def draw_box(name: str, table: Table, x: float, y: float, width: float, height: float,
                 header: str, max_lines: int = 18) -> None:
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
        lines = [c.name + (" *" if c.is_key else "") + (" (fk)" if c.is_hidden else "")
                 for c in table.columns]
        if table.measures:
            lines.append("--- measures ---")
            lines += [m.name for m in table.measures]
        for idx, line in enumerate(lines[:max_lines]):
            weight = "bold" if line.startswith("---") else "normal"
            ax.text(x + 2.5, y + height - 12 - idx * 3.1, line,
                    fontsize=7.6, family="monospace", color="#0F172A",
                    fontweight=weight, zorder=4)
        if len(lines) > max_lines:
            ax.text(x + 2.5, y + height - 12 - max_lines * 3.1 - 1,
                    f"... +{len(lines) - max_lines} more", fontsize=7.4,
                    family="monospace", color="#64748B", style="italic", zorder=4)

    # Employee is tall (32 columns + 8 measures): show head and tail, marker in middle
    draw_box("Employee", fact, 34, 4, 32, 74, "#1D4ED8", max_lines=17)
    ax.text(36.5, 4 + 74 - 12 - 17 * 3.1 - 5.5, "...", fontsize=9, color="#94A3B8",
            family="monospace", zorder=4)

    for name, (x, y) in positions.items():
        table = tables[name]
        height = max(22, 9 + 3.1 * (len(table.columns) + len(table.measures) + 1))
        draw_box(name, table, x, y, 24, height, "#0F766E", max_lines=8)

    anchors = {"Department": (28, positions["Department"][1] + 10),
               "JobRole": (72, positions["JobRole"][1] + 10)}
    for rel in relationships:
        tx, ty = anchors[rel.to_table]
        arrow = FancyArrowPatch((tx, ty), (50, 44),
                                arrowstyle="-|>", mutation_scale=14,
                                linewidth=1.5, color="#64748B",
                                linestyle="--", zorder=1)
        ax.add_patch(arrow)
        ax.text((tx + 50) / 2, (ty + 44) / 2 + 2,
                f"{rel.from_column}\n-> {rel.to_column}",
                fontsize=7.4, ha="center", color="#475569",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.9),
                zorder=5)

    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def attrition_by_department_chart(dept: pd.DataFrame, path: Path | None = None) -> Path:
    """Attrition rate by department with headcount labels - the headline cut."""
    path = path or CHARTS / "attrition_by_department.png"
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.bar(dept["Department"], dept["attrition_rate"] * 100,
                  color=["#DC2626" if r >= dept["attrition_rate"].mean() * 100 else "#2563EB"
                         for r in dept["attrition_rate"] * 100],
                  width=0.55)
    overall = dept["attrition_count"].sum() / dept["headcount"].sum() * 100
    ax.axhline(overall, linestyle="--", linewidth=1.4, color="#6B7280",
               label=f"Overall {overall:.1f}%")
    for bar, (_, row) in zip(bars, dept.iterrows()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                f"{row['attrition_rate']:.1%}\n{int(row['attrition_count'])}/{int(row['headcount'])}",
                ha="center", va="bottom", fontsize=9.5, color="#1F2937")
    ax.set_ylabel("Attrition rate (%)")
    ax.set_title("Attrition rate by department - IBM HR extract (n=1,470)",
                 fontsize=13, fontweight="bold")
    ax.set_ylim(0, max(dept["attrition_rate"]) * 100 * 1.35)
    ax.legend(frameon=False, loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def attrition_by_jobrole_chart(roles: pd.DataFrame, path: Path | None = None) -> Path:
    """Attrition rate by job role, horizontal and sorted - the drill-down cut."""
    path = path or CHARTS / "attrition_by_jobrole.png"
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ordered = roles.iloc[::-1]
    colors = ["#DC2626" if r >= 0.25 else "#F59E0B" if r >= 0.16 else "#2563EB"
              for r in ordered["attrition_rate"]]
    bars = ax.barh(ordered["JobRole"], ordered["attrition_rate"] * 100, color=colors)
    for bar, (_, row) in zip(bars, ordered.iterrows()):
        ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2,
                f"{row['attrition_rate']:.1%} ({int(row['attrition_count'])})",
                va="center", fontsize=9, color="#1F2937")
    ax.set_xlabel("Attrition rate (%)")
    ax.set_title("Attrition rate by job role", fontsize=13, fontweight="bold")
    ax.set_xlim(0, ordered["attrition_rate"].max() * 100 * 1.3)
    ax.grid(axis="x", linestyle=":", alpha=0.45)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path


def income_distribution_chart(df: pd.DataFrame, path: Path | None = None) -> Path:
    """Monthly income distribution for leavers vs stayers - the pay story."""
    path = path or CHARTS / "income_leavers_vs_stayers.png"
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bins = range(0, int(df["MonthlyIncome"].max()) + 500, 500)
    stayers = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
    leavers = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
    ax.hist(stayers, bins=bins, alpha=0.65, color="#2563EB", label="Stayers")
    ax.hist(leavers, bins=bins, alpha=0.75, color="#DC2626", label="Leavers")
    ax.axvline(stayers.mean(), color="#1D4ED8", linestyle="--", linewidth=1.5,
               label=f"Stayer mean ${stayers.mean():,.0f}")
    ax.axvline(leavers.mean(), color="#991B1B", linestyle="--", linewidth=1.5,
               label=f"Leaver mean ${leavers.mean():,.0f}")
    ax.set_xlabel("Monthly income (USD)")
    ax.set_ylabel("Employees")
    ax.set_title("Monthly income distribution - leavers vs stayers",
                 fontsize=13, fontweight="bold")
    ax.legend(frameon=False)
    ax.grid(axis="y", linestyle=":", alpha=0.45)
    fig.tight_layout()
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return path
