"""Charts for the Global Sales visualization project.

Static charts -> outputs/charts/*.png (Matplotlib / Seaborn)
Interactive   -> outputs/charts/*.html (Plotly, standalone files)
"""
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
GOLD = "#BF8F00"
PALETTE = ["#2F5597", "#548235", "#C00000", "#BF8F00", "#7030A0", "#2E75B6", "#548235"]

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def _fmt_money(x, _pos=None) -> str:
    if abs(x) >= 1e6:
        return f"${x/1e6:.1f}M"
    if abs(x) >= 1e3:
        return f"${x/1e3:.0f}K"
    return f"${x:.0f}"


# ---------------------------------------------------------------- static PNG


def market_bar(market: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.8))
    sns.barplot(data=market, x="sales", y="Market", color=ACCENT, ax=ax)
    for i, row in market.reset_index(drop=True).iterrows():
        ax.text(row["sales"] * 1.01, i, _fmt_money(row["sales"]), va="center", fontsize=8)
    ax.set_title("Sales by market (2011-2014)")
    ax.set_xlabel("Sales")
    ax.set_ylabel("")
    ax.set_xlim(0, market["sales"].max() * 1.18)
    return _save(fig, "01_sales_by_market.png")


def top_countries_bar(top: pd.DataFrame) -> Path:
    data = top.sort_values("sales")
    fig, ax = plt.subplots(figsize=(8, 5.2))
    colors = [GREEN if p > 0 else RED for p in data["profit"]]
    ax.barh(data["Country"], data["sales"], color=colors)
    ax.set_title("Top 15 countries by sales (green = profitable, red = loss)")
    ax.set_xlabel("Sales")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_fmt_money))
    return _save(fig, "02_top_countries.png")


def monthly_line(monthly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(monthly["Order Date"], monthly["sales"], color=NAVY, linewidth=1.3, label="monthly sales")
    ax.plot(monthly["Order Date"], monthly["sales"].rolling(12).mean(),
            color=RED, linewidth=2, label="12-month rolling mean")
    ax.set_title("Global monthly sales with 12-month trend")
    ax.set_ylabel("Sales")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_fmt_money))
    ax.legend()
    return _save(fig, "03_monthly_trend.png")


def heatmap_category(matrix: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 6))
    sns.heatmap(matrix / 1000, cmap="YlGnBu", annot=False, linewidths=0.4, ax=ax,
                cbar_kws={"label": "Sales ($000)"})
    ax.set_title("Sales by sub-category and category ($ thousands)")
    ax.set_xlabel("")
    ax.set_ylabel("")
    return _save(fig, "04_category_heatmap.png")


def profit_scatter(df_sample: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for category, color in zip(sorted(df_sample["Category"].unique()), PALETTE):
        sub = df_sample[df_sample["Category"] == category]
        ax.scatter(sub["Sales"], sub["Profit"], s=9, alpha=0.45, label=category, color=color)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Order-level profit vs sales")
    ax.set_xlabel("Sales")
    ax.set_ylabel("Profit")
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_fmt_money))
    ax.legend()
    return _save(fig, "05_profit_vs_sales.png")


def segment_donut(segment: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6, 4.4))
    ax.pie(segment["sales"], labels=segment["Segment"], autopct="%1.1f%%",
           colors=[ACCENT, GREEN, GOLD], startangle=90,
           wedgeprops={"width": 0.42, "edgecolor": "white"})
    ax.set_title("Sales share by customer segment")
    return _save(fig, "06_segment_donut.png")


def yearly_growth_bar(yearly: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    data = yearly.dropna(subset=["yoy_pct"])
    colors = [GREEN if v > 0 else RED for v in data["yoy_pct"]]
    ax.bar(data["year"].astype(str), data["yoy_pct"], color=colors, width=0.55)
    for i, v in enumerate(data["yoy_pct"]):
        ax.text(i, v + (1 if v > 0 else -3), f"{v:+.1f}%", ha="center", fontsize=9, fontweight="bold")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title("Year-over-year sales growth")
    ax.set_ylabel("YoY %")
    return _save(fig, "07_yoy_growth.png")


def discount_margin_scatter(dm: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8, 4.4))
    sample = dm.sample(min(len(dm), 6000), random_state=42)
    sns.scatterplot(data=sample, x="Discount", y="margin_pct", hue="Category",
                    s=12, alpha=0.4, ax=ax, palette=PALETTE[:3])
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Discount vs profit margin (sampled orders)")
    ax.set_xlabel("Discount")
    ax.set_ylabel("Profit margin %")
    ax.set_ylim(-60, 60)
    return _save(fig, "08_discount_vs_margin.png")


def ship_mode_bars(ship: pd.DataFrame) -> Path:
    fig, ax1 = plt.subplots(figsize=(7.5, 3.6))
    sns.barplot(data=ship, x="Ship Mode", y="orders", color=ACCENT, ax=ax1)
    ax1.set_title("Shipping modes: order volume and average shipping cost")
    ax1.set_ylabel("Orders")
    ax2 = ax1.twinx()
    ax2.plot(ship["Ship Mode"], ship["avg_shipping"], color=RED, marker="o", linewidth=2,
             label="avg shipping cost")
    ax2.set_ylabel("Avg shipping cost ($)", color=RED)
    ax2.legend(loc="upper right")
    return _save(fig, "09_ship_modes.png")


# ------------------------------------------------------------- interactive


def choropleth_html(countries: pd.DataFrame) -> Path:
    import plotly.express as px
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig = px.choropleth(
        countries, locations="Country", locationmode="country names",
        color="sales", hover_name="Country",
        hover_data={"sales": ":,.0f", "profit": ":,.0f", "margin_pct": True, "Market": True},
        color_continuous_scale="Blues", title="Global sales by country (2011-2014)")
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0), coloraxis_colorbar_title="Sales $")
    path = CHART_DIR / "10_interactive_map.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def trend_dashboard_html(monthly: pd.DataFrame, segment: pd.DataFrame) -> Path:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=2, cols=2,
                        specs=[[{"colspan": 2}, None], [{"type": "pie"}, {}]],
                        subplot_titles=("Monthly sales (hover for detail)",
                                        "Segment share", "Monthly profit"))
    fig.add_trace(go.Scatter(x=monthly["Order Date"], y=monthly["sales"],
                             mode="lines", name="sales", line=dict(color=ACCENT)),
                  row=1, col=1)
    fig.add_trace(go.Pie(labels=segment["Segment"], values=segment["sales"], name="segment"),
                  row=2, col=1)
    fig.add_trace(go.Bar(x=monthly["Order Date"], y=monthly["profit"],
                         name="profit", marker_color=GREEN),
                  row=2, col=2)
    fig.update_layout(height=760, title_text="Global sales interactive dashboard",
                      showlegend=False)
    path = CHART_DIR / "11_interactive_dashboard.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def make_all(df, market, top, monthly, yearly, matrix, segment, ship, dm, countries) -> list[Path]:
    sample = df.sample(min(len(df), 4000), random_state=42)
    paths = [
        market_bar(market),
        top_countries_bar(top),
        monthly_line(monthly),
        heatmap_category(matrix),
        profit_scatter(sample),
        segment_donut(segment),
        yearly_growth_bar(yearly),
        discount_margin_scatter(dm),
        ship_mode_bars(ship),
        choropleth_html(countries),
        trend_dashboard_html(monthly, segment),
    ]
    return paths
