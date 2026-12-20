"""Charts for the COVID-19 visualization project.

Static -> outputs/charts/*.png ; interactive -> outputs/charts/*.html
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

NAVY = "#1F3864"
ACCENT = "#2F5597"
GREEN = "#548235"
RED = "#C00000"
GOLD = "#BF8F00"
PALETTE = ["#2F5597", "#C00000", "#548235", "#BF8F00", "#7030A0",
           "#2E75B6", "#ED7D31", "#7F7F7F", "#00B0F0", "#548235"]

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def _fmt(x, _pos=None) -> str:
    if abs(x) >= 1e6:
        return f"{x/1e6:.0f}M"
    if abs(x) >= 1e3:
        return f"{x/1e3:.0f}K"
    return f"{x:.0f}"


# ------------------------------------------------------------------ static


def global_cumulative(world: pd.DataFrame) -> Path:
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.6), sharex=True)
    axes[0].plot(world["date"], world["cumulative_cases"], color=NAVY, linewidth=1.6)
    axes[0].set_title("Global cumulative confirmed cases")
    axes[0].set_ylabel("Cases")
    axes[0].set_yscale("log")
    axes[1].plot(world["date"], world["cumulative_deaths"], color=RED, linewidth=1.6)
    axes[1].set_title("Global cumulative deaths")
    axes[1].set_ylabel("Deaths")
    axes[1].set_yscale("log")
    for ax in axes:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    return _save(fig, "01_global_cumulative.png")


def global_daily_wave(world: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.bar(world["date"], world["new_cases"], color="#B4C7E7", width=1.0, label="daily new cases")
    ax.plot(world["date"], world["cases_ma7"], color=RED, linewidth=1.8, label="7-day average")
    ax.set_title("Global daily new cases - the four major waves")
    ax.set_ylabel("New cases")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    ax.legend()
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    return _save(fig, "02_global_daily_wave.png")


def top_bar(tops: pd.DataFrame, metric: str, title: str, name: str, color: str) -> Path:
    data = tops.sort_values(metric)
    fig, ax = plt.subplots(figsize=(8, 5.0))
    ax.barh(data["location"], data[metric], color=color)
    ax.set_title(title)
    ax.set_xlabel(metric.replace("_", " ").title())
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    return _save(fig, name)


def trajectories_log(traj: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for i, col in enumerate(traj.columns):
        ax.plot(traj.index, traj[col], linewidth=1.5, label=col, color=PALETTE[i % len(PALETTE)])
    ax.set_yscale("log")
    ax.set_title("Cumulative cases - top 10 countries (log scale)")
    ax.set_ylabel("Total cases")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    ax.legend(fontsize=8, ncol=2)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    return _save(fig, "05_trajectories_log.png")


def continent_share(cont: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(cont["continent"], cont["case_share_pct"], color=PALETTE[:len(cont)])
    for i, v in enumerate(cont["case_share_pct"]):
        ax.text(i, v + 0.7, f"{v}%", ha="center", fontweight="bold", fontsize=9)
    ax.set_title("Share of global confirmed cases by continent")
    ax.set_ylabel("% of cases")
    ax.set_ylim(0, cont["case_share_pct"].max() * 1.18)
    return _save(fig, "06_continent_share.png")


def monthly_heatmap(matrix: pd.DataFrame) -> Path:
    months = matrix.columns
    fig, ax = plt.subplots(figsize=(10, 5.4))
    sns.heatmap(np.log10(matrix + 1), cmap="YlOrRd", linewidths=0.3, ax=ax,
                yticklabels=matrix.index,
                xticklabels=[c.strftime("%Y-%m") if i % 3 == 0 else ""
                             for i, c in enumerate(months)],
                cbar_kws={"label": "log10(monthly new cases + 1)"})
    ax.set_title("Monthly new cases by country - top 15 (darker = worse)")
    ax.set_xlabel("Month")
    ax.set_ylabel("")
    return _save(fig, "07_monthly_heatmap.png")


def cfr_scatter(totals: pd.DataFrame) -> Path:
    data = totals[totals["cases"] >= 10000].copy()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    sc = ax.scatter(data["cases"], data["deaths"], c=data["cfr_pct"], cmap="RdYlGn_r",
                    s=26, alpha=0.75, edgecolor="grey", linewidth=0.4)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Deaths vs cases by country (colour = case fatality rate)")
    ax.set_xlabel("Total cases (log)")
    ax.set_ylabel("Total deaths (log)")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(_fmt))
    cb = fig.colorbar(sc, ax=ax)
    cb.set_label("CFR %")
    # label a few extremes
    for _, row in data.nlargest(3, "cfr_pct").iterrows():
        ax.annotate(row["location"], (row["cases"], row["deaths"]), fontsize=7,
                    xytext=(4, 4), textcoords="offset points")
    return _save(fig, "08_cfr_scatter.png")


def cfr_bar(cfr: pd.DataFrame, n: int = 15) -> Path:
    data = cfr.head(n).sort_values("cfr_pct")
    fig, ax = plt.subplots(figsize=(8, 5.0))
    colors = [RED if v > 2 else GOLD if v > 1 else GREEN for v in data["cfr_pct"]]
    ax.barh(data["location"], data["cfr_pct"], color=colors)
    ax.axvline(1.02, color="black", linestyle="--", linewidth=1,
               label="global average (1.02%)")
    ax.set_title(f"Case fatality rate - top {n} countries by cases (>10k cases)")
    ax.set_xlabel("Deaths / cases %")
    ax.legend()
    return _save(fig, "09_cfr_bar.png")


# -------------------------------------------------------------- interactive


def choropleth_html(totals: pd.DataFrame) -> Path:
    import plotly.express as px
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig = px.choropleth(
        totals, locations="location", locationmode="country names",
        color="cases_per_million", hover_name="location",
        hover_data={"cases": ":,.0f", "deaths": ":,.0f", "cfr_pct": True,
                    "cases_per_million": ":,.0f"},
        color_continuous_scale="Reds",
        title="COVID-19 confirmed cases per million people")
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0),
                      coloraxis_colorbar_title="Cases / M")
    path = CHART_DIR / "10_interactive_map.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def trends_html(traj: pd.DataFrame) -> Path:
    import plotly.graph_objects as go
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig = go.Figure()
    for col in traj.columns:
        fig.add_trace(go.Scatter(x=traj.index, y=traj[col], mode="lines", name=col))
    fig.update_layout(title="Cumulative cases by country (log scale - toggle linear/log)",
                      yaxis_type="log", xaxis_title="Date", yaxis_title="Total cases",
                      hovermode="x unified", height=560)
    path = CHART_DIR / "11_interactive_trends.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def make_all(world, tops_cases, tops_deaths, traj, cont, matrix, totals, cfr) -> list[Path]:
    return [
        global_cumulative(world),
        global_daily_wave(world),
        top_bar(tops_cases, "cases", "Top 15 countries by confirmed cases",
                "03_top15_cases.png", ACCENT),
        top_bar(tops_deaths, "deaths", "Top 15 countries by deaths",
                "04_top15_deaths.png", RED),
        trajectories_log(traj),
        continent_share(cont),
        monthly_heatmap(matrix),
        cfr_scatter(totals),
        cfr_bar(cfr),
        choropleth_html(totals),
        trends_html(traj),
    ]
