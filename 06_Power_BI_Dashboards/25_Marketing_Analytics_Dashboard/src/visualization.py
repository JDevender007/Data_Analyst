"""Charts for the marketing analysis (matplotlib, non-interactive backend)."""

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


def chart_conversion_by_month(month_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    rates = month_df["conversion_rate"] * 100
    best = rates.idxmax()
    colors = [CORAL if i == best else NAVY for i in range(len(month_df))]
    ax.bar(range(len(month_df)), rates, color=colors, width=0.62)
    ax.set_xticks(range(len(month_df)))
    ax.set_xticklabels(month_df["Month Key"], fontsize=9)
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Conversion rate by month (calendar order)", fontweight="bold", loc="left")
    for i, r in enumerate(rates):
        ax.text(i, r + 0.4, f"{r:.1f}%", ha="center", fontsize=8, fontweight="bold")
    ax.set_ylim(0, rates.max() * 1.18)
    _save(fig, path)


def chart_visitor_conversion(visitor_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.8, 3.6))
    y = np.arange(len(visitor_df))
    ax.barh(y, visitor_df["conversion_rate"] * 100, color=[TEAL, AMBER, GREY], height=0.55)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['Visitor Type Label']}\n({r['sessions']:,} sessions)"
                        for _, r in visitor_df.iterrows()], fontsize=9)
    ax.set_xlabel("Conversion rate (%)")
    ax.set_title("New visitors convert at nearly twice the rate of returning ones",
                 fontweight="bold", loc="left")
    for i, v in enumerate(visitor_df["conversion_rate"] * 100):
        ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, (visitor_df["conversion_rate"] * 100).max() * 1.25)
    _save(fig, path)


def chart_page_value_bands(bands_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    rates = bands_df["conversion_rate"] * 100
    ax.bar(range(len(bands_df)), rates, color=[GREY, NAVY, TEAL, AMBER, CORAL], width=0.6)
    ax.set_xticks(range(len(bands_df)))
    ax.set_xticklabels([f"{b}\n({n:,} sessions)" for b, n in
                        zip(bands_df["Page Value Band"], bands_df["sessions"])], fontsize=8.5)
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Page value band vs conversion rate", fontweight="bold", loc="left")
    for i, r in enumerate(rates):
        ax.text(i, r + 1.2, f"{r:.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, 100)
    _save(fig, path)


def chart_page_value_concentration(bands_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 4.0))
    x = np.arange(len(bands_df))
    w = 0.36
    ax.bar(x - w / 2, bands_df["session_share"] * 100, w, color=NAVY, label="Share of sessions")
    ax.bar(x + w / 2, bands_df["conversion_share"] * 100, w, color=CORAL,
           label="Share of conversions")
    ax.set_xticks(x)
    ax.set_xticklabels(bands_df["Page Value Band"], fontsize=9)
    ax.set_ylabel("Share (%)")
    ax.set_title("A fifth of sessions carries four fifths of the purchases",
                 fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=9)
    _save(fig, path)


def chart_exit_rate(exit_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    rates = exit_df["conversion_rate"] * 100
    ax.plot(range(len(exit_df)), rates, marker="o", color=CORAL, lw=2.2, markersize=7)
    ax.set_xticks(range(len(exit_df)))
    ax.set_xticklabels(exit_df["exit_bin"], rotation=20, ha="right", fontsize=8)
    ax.set_xlabel("Exit-rate quintile (low → high)")
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Higher exit rate, lower conversion (monotone across quintiles)",
                 fontweight="bold", loc="left")
    for i, r in enumerate(rates):
        ax.text(i, r + 0.5, f"{r:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    _save(fig, path)


def chart_traffic(traffic_df: pd.DataFrame, path: Path, top: int = 10) -> None:
    d = traffic_df.head(top)
    fig, ax1 = plt.subplots(figsize=(9.5, 4.2))
    ax1.bar(range(len(d)), d["sessions"], color=NAVY, width=0.62, alpha=0.9)
    ax1.set_xticks(range(len(d)))
    ax1.set_xticklabels(d["Traffic Source"].str.replace("Traffic source ", "T"),
                        fontsize=9)
    ax1.set_ylabel("Sessions")
    ax1.set_title(f"Top {top} traffic sources: volume vs conversion rate",
                  fontweight="bold", loc="left")
    ax2 = ax1.twinx()
    ax2.plot(range(len(d)), d["conversion_rate"] * 100, color=CORAL, marker="o",
             lw=2, markersize=5)
    ax2.set_ylabel("Conversion rate (%)", color=CORAL)
    ax2.tick_params(axis="y", colors=CORAL)
    ax2.grid(False)
    _save(fig, path)


def chart_depth(depth_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.0, 3.9))
    rates = depth_df["conversion_rate"] * 100
    ax.bar(range(len(depth_df)), rates, color=TEAL, width=0.6)
    ax.set_xticks(range(len(depth_df)))
    ax.set_xticklabels([f"{b}\n({n:,})" for b, n in
                        zip(depth_df["pages_bin"], depth_df["sessions"])], fontsize=7.5)
    ax.set_xlabel("Total pages viewed (quintile, sessions)")
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Deeper sessions convert more", fontweight="bold", loc="left")
    for i, r in enumerate(rates):
        ax.text(i, r + 0.4, f"{r:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
    _save(fig, path)


def chart_dashboard_layout(path: Path) -> None:
    """Mock of the PBIR page layout so the report can be reviewed without Power BI."""
    boxes = [
        ("Title banner", 18, 18, 1244, 76, GREY),
        ("Sessions", 18, 112, 296, 140, NAVY),
        ("Conversions", 334, 112, 296, 140, NAVY),
        ("Conversion rate", 650, 112, 296, 140, NAVY),
        ("Avg page value", 966, 112, 296, 140, NAVY),
        ("Conversion by month", 18, 272, 560, 196, TEAL),
        ("Page value bands", 596, 272, 380, 196, TEAL),
        ("Visitor donut", 994, 272, 268, 196, TEAL),
        ("Traffic table", 18, 486, 964, 212, AMBER),
        ("Month slicer", 1000, 486, 262, 212, AMBER),
    ]
    fig, ax = plt.subplots(figsize=(12.8, 7.2))
    ax.set_xlim(0, 1280)
    ax.set_ylim(720, 0)
    ax.set_aspect("equal")
    ax.axis("off")
    for label, x, y, w, h, color in boxes:
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, alpha=0.16,
                                  edgecolor=color, lw=1.4))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=9.5, color="#111827", fontweight="bold")
    ax.set_title("Marketing Dashboard layout (1280x720) - 10 visuals",
                 fontweight="bold", loc="left", fontsize=12)
    _save(fig, path)


def build_all_charts(sessions: pd.DataFrame, months: pd.DataFrame,
                     visitors: pd.DataFrame, traffic: pd.DataFrame,
                     out_dir: Path) -> list[Path]:
    """Generate every project chart into `out_dir` and return the paths."""
    out_dir = Path(out_dir)
    paths: list[Path] = []
    month_df = analysis.month_summary(sessions, months)
    visitor_df = analysis.visitor_summary(sessions, visitors)
    traffic_df = analysis.traffic_summary(sessions, traffic)
    bands_df = analysis.page_value_bands(sessions)
    exit_df = analysis.exit_rate_summary(sessions)
    depth_df = analysis.depth_summary(sessions)

    chart_conversion_by_month(month_df, out_dir / "conversion_by_month.png")
    paths.append(out_dir / "conversion_by_month.png")
    chart_visitor_conversion(visitor_df, out_dir / "visitor_conversion.png")
    paths.append(out_dir / "visitor_conversion.png")
    chart_page_value_bands(bands_df, out_dir / "page_value_bands.png")
    paths.append(out_dir / "page_value_bands.png")
    chart_page_value_concentration(bands_df, out_dir / "page_value_concentration.png")
    paths.append(out_dir / "page_value_concentration.png")
    chart_exit_rate(exit_df, out_dir / "exit_rate_vs_conversion.png")
    paths.append(out_dir / "exit_rate_vs_conversion.png")
    chart_traffic(traffic_df, out_dir / "traffic_conversion.png")
    paths.append(out_dir / "traffic_conversion.png")
    chart_depth(depth_df, out_dir / "depth_vs_conversion.png")
    paths.append(out_dir / "depth_vs_conversion.png")
    chart_dashboard_layout(out_dir / "dashboard_layout.png")
    paths.append(out_dir / "dashboard_layout.png")
    return paths
