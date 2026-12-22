"""Charts for the supply chain analysis (matplotlib, non-interactive backend)."""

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


def chart_late_by_shipping(shipping_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 4.0))
    d = shipping_df.sort_values("late_rate", ascending=False)
    rates = d["late_rate"] * 100
    ax.bar(range(len(d)), rates, color=[CORAL if r > 50 else TEAL for r in rates], width=0.6)
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels([f"{m}\n(promises {int(s)} day{'s' if s != 1 else ''})"
                        for m, s in zip(d["Shipping Mode Key"], d["Scheduled Days"])], fontsize=8.5)
    ax.set_ylabel("Late delivery rate (%)")
    ax.set_title("Faster shipping modes are late MORE often - the promise is tighter",
                 fontweight="bold", loc="left")
    for i, r in enumerate(rates):
        ax.text(i, r + 1.5, f"{r:.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, 108)
    ax.axhline(100, color=GREY, ls=":", lw=0.9)
    _save(fig, path)


def chart_sales_by_market(market_df: pd.DataFrame, path: Path) -> None:
    fig, ax1 = plt.subplots(figsize=(8.8, 3.9))
    d = market_df.sort_values("total_sales", ascending=True)
    y = np.arange(len(d))
    ax1.barh(y, d["total_sales"] / 1e6, color=NAVY, height=0.58)
    ax1.set_yticks(y)
    ax1.set_yticklabels(d["Market"], fontsize=9)
    ax1.set_xlabel("Total sales (USD millions)")
    ax1.set_title("Sales by market - late rate is flat (~55%) everywhere",
                  fontweight="bold", loc="left")
    for i, v in enumerate(d["total_sales"] / 1e6):
        ax1.text(v + 0.1, i, f"${v:.1f}M", va="center", fontsize=8.5)
    ax1.set_xlim(0, (d["total_sales"] / 1e6).max() * 1.22)
    _save(fig, path)


def chart_monthly_trend(trend_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 3.9))
    x = np.arange(len(trend_df))
    ax.plot(x, trend_df["total_sales"] / 1e6, color=NAVY, lw=1.6, label="Sales")
    ax.plot(x, trend_df["total_profit"] / 1e6, color=TEAL, lw=1.6, label="Profit")
    ax.axhline(0, color=GREY, lw=0.8)
    ticks = [i for i, m in enumerate(trend_df["Year Month"]) if m.endswith("-01")]
    ax.set_xticks(ticks)
    ax.set_xticklabels([trend_df["Year Month"].iloc[i][:4] for i in ticks], fontsize=9)
    ax.set_ylabel("USD millions")
    ax.set_title("Monthly sales and profit (2015-2018)", fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    _save(fig, path)


def chart_profit_by_department(dept_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 4.2))
    d = dept_df.sort_values("total_profit")
    y = np.arange(len(d))
    colors = [CORAL if p < 0 else TEAL for p in d["total_profit"]]
    ax.barh(y, d["total_profit"] / 1e3, color=colors, height=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels(d["Department"], fontsize=9)
    ax.axvline(0, color="#111827", lw=1)
    ax.set_xlabel("Total profit (USD thousands)")
    ax.set_title("Profit by department", fontweight="bold", loc="left")
    _save(fig, path)


def chart_delivery_status(status_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    d = status_df.sort_values("order_lines", ascending=False)
    colors = {"Late delivery": CORAL, "Advance shipping": TEAL,
              "Shipping on time": NAVY, "Shipping canceled": GREY}
    ax.bar(range(len(d)), d["order_lines"] / 1e3,
           color=[colors.get(s, AMBER) for s in d["Delivery Status"]], width=0.6)
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels(d["Delivery Status"], fontsize=9)
    ax.set_ylabel("Order lines (thousands)")
    ax.set_title("Delivery status mix - late delivery is the largest bucket",
                 fontweight="bold", loc="left")
    for i, (n, sh) in enumerate(zip(d["order_lines"], d["share"])):
        ax.text(i, n / 1e3 + 1.5, f"{sh:.1%}", ha="center", fontsize=9, fontweight="bold")
    _save(fig, path)


def chart_profit_distribution(lines: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 3.9))
    profits = lines["Profit"].clip(-400, 400)
    ax.hist(profits, bins=80, color=NAVY, alpha=0.85)
    ax.axvline(0, color=CORAL, lw=1.6)
    dist = analysis.profit_distribution(lines)
    ax.set_xlabel("Line profit (USD, clipped to ±400 for display)")
    ax.set_ylabel("Order lines")
    ax.set_title(f"{dist['loss_line_share']:.1%} of lines lose money "
                 f"(net ${dist['net_profit']:,.0f})", fontweight="bold", loc="left")
    ax.annotate(f"loss lines: ${dist['loss_amount']:,.0f}",
                xy=(0.02, 0.92), xycoords="axes fraction", fontsize=9, color=CORAL)
    ax.annotate(f"gross profit: ${dist['gross_profit']:,.0f}",
                xy=(0.55, 0.92), xycoords="axes fraction", fontsize=9, color=TEAL)
    _save(fig, path)


def chart_late_by_market(market_df: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    d = market_df.sort_values("late_rate", ascending=False)
    rates = d["late_rate"] * 100
    ax.bar(range(len(d)), rates, color=AMBER, width=0.6)
    ax.axhline(rates.mean(), color=CORAL, ls="--", lw=1.2,
               label=f"mean {rates.mean():.1f}%")
    ax.set_xticks(range(len(d)))
    ax.set_xticklabels(d["Market"], fontsize=9)
    ax.set_ylim(0, 70)
    ax.set_ylabel("Late delivery rate (%)")
    ax.set_title("Late rate across markets: a systemic problem, not a regional one",
                 fontweight="bold", loc="left")
    ax.legend(frameon=False, fontsize=9)
    for i, r in enumerate(rates):
        ax.text(i, r + 1.2, f"{r:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
    _save(fig, path)


def chart_dashboard_layout(path: Path) -> None:
    """Mock of the PBIR page layout so the report can be reviewed without Power BI."""
    boxes = [
        ("Title banner", 18, 18, 1244, 76, GREY),
        ("Orders", 18, 112, 296, 140, NAVY),
        ("Total sales", 334, 112, 296, 140, NAVY),
        ("Profit margin", 650, 112, 296, 140, NAVY),
        ("Late delivery rate", 966, 112, 296, 140, NAVY),
        ("Late by shipping mode", 18, 272, 560, 196, TEAL),
        ("Sales by market", 596, 272, 380, 196, TEAL),
        ("Sales by month", 994, 272, 268, 196, TEAL),
        ("Market table", 18, 486, 964, 212, AMBER),
        ("Year slicer", 1000, 486, 262, 212, AMBER),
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
    ax.set_title("Supply Chain Dashboard layout (1280x720) - 10 visuals",
                 fontweight="bold", loc="left", fontsize=12)
    _save(fig, path)


def build_all_charts(model: dict[str, pd.DataFrame], out_dir: Path) -> list[Path]:
    """Generate every project chart into `out_dir` and return the paths."""
    out_dir = Path(out_dir)
    lines, date = model["OrderLine"], model["Date"]
    product, region, modes = model["Product"], model["Region"], model["ShippingMode"]

    paths: list[Path] = []
    jobs = [
        ("late_by_shipping.png", lambda p: chart_late_by_shipping(
            analysis.shipping_summary(lines, modes), p)),
        ("sales_by_market.png", lambda p: chart_sales_by_market(
            analysis.market_summary(lines, region), p)),
        ("monthly_trend.png", lambda p: chart_monthly_trend(
            analysis.monthly_trend(lines, date), p)),
        ("profit_by_department.png", lambda p: chart_profit_by_department(
            analysis.department_summary(lines, product), p)),
        ("delivery_status_mix.png", lambda p: chart_delivery_status(
            analysis.delivery_status_mix(lines), p)),
        ("profit_distribution.png", lambda p: chart_profit_distribution(lines, p)),
        ("late_by_market.png", lambda p: chart_late_by_market(
            analysis.market_summary(lines, region), p)),
        ("dashboard_layout.png", chart_dashboard_layout),
    ]
    for name, job in jobs:
        target = out_dir / name
        job(target)
        paths.append(target)
    return paths
