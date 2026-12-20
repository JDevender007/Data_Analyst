"""Charts for the World Bank economic visualization.

Static -> outputs/charts/*.png ; interactive -> outputs/charts/*.html
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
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
           "#2E75B6", "#ED7D31", "#00B0F0", "#7F7F7F", "#548235"]

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def _money(x, _pos=None) -> str:
    if abs(x) >= 1e12:
        return f"${x/1e12:.1f}T"
    if abs(x) >= 1e9:
        return f"${x/1e9:.0f}B"
    return f"${x/1e6:.0f}M"


def _pop(x, _pos=None) -> str:
    if abs(x) >= 1e9:
        return f"{x/1e9:.1f}B"
    return f"{x/1e6:.0f}M"


# ------------------------------------------------------------------ static


def top_gdp_bar(top: pd.DataFrame) -> Path:
    data = top.sort_values("gdp_usd")
    fig, ax = plt.subplots(figsize=(8, 5.0))
    ax.barh(data["country"], data["gdp_usd"], color=ACCENT)
    for i, v in enumerate(data["gdp_usd"]):
        ax.text(v * 1.01, i, _money(v), va="center", fontsize=8)
    ax.set_title("Top 15 economies by GDP (latest year, current US$)")
    ax.set_xlabel("GDP")
    ax.set_xlim(0, data["gdp_usd"].max() * 1.16)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_money))
    return _save(fig, "01_top15_gdp.png")


def region_share_bar(reg: pd.DataFrame) -> Path:
    data = reg.sort_values("share_pct")
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.barh(data["region"], data["share_pct"], color=PALETTE[:len(data)])
    for i, v in enumerate(data["share_pct"]):
        ax.text(v + 0.6, i, f"{v}%", va="center", fontweight="bold", fontsize=9)
    ax.set_title("Share of global GDP by World Bank region")
    ax.set_xlabel("% of GDP")
    ax.set_xlim(0, data["share_pct"].max() * 1.2)
    return _save(fig, "02_region_share.png")


def growth_lines(wide: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for i, col in enumerate(wide.columns):
        ax.plot(wide.index, wide[col], linewidth=1.6, marker="o", markersize=3,
                label=col, color=PALETTE[i % len(PALETTE)])
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Real GDP growth by major economy (annual %)")
    ax.set_ylabel("GDP growth %")
    ax.set_xlabel("Year")
    ax.legend(fontsize=8, ncol=3)
    return _save(fig, "03_gdp_growth_major.png")


def bubble_scatter(b: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 5.4))
    sizes = np.sqrt(b["population"]) / 35
    sc = ax.scatter(b["gdp_per_capita"], b["gdp_growth"], s=sizes,
                    c=b["gdp_growth"], cmap="RdYlGn", alpha=0.65,
                    edgecolor="grey", linewidth=0.5)
    ax.set_xscale("log")
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("GDP per capita vs GDP growth (bubble = population)")
    ax.set_xlabel("GDP per capita (US$, log)")
    ax.set_ylabel("GDP growth %")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    for _, row in b.nlargest(6, "population").iterrows():
        ax.annotate(row["country"], (row["gdp_per_capita"], row["gdp_growth"]),
                    fontsize=7, xytext=(5, 4), textcoords="offset points")
    fig.colorbar(sc, ax=ax, label="GDP growth %")
    return _save(fig, "04_bubble_growth_vs_wealth.png")


def population_bar(top: pd.DataFrame) -> Path:
    data = top.sort_values("population")
    fig, ax = plt.subplots(figsize=(8, 5.0))
    ax.barh(data["country"], data["population"], color=GREEN)
    for i, v in enumerate(data["population"]):
        ax.text(v * 1.01, i, _pop(v), va="center", fontsize=8)
    ax.set_title("Top 15 countries by population")
    ax.set_xlabel("Population")
    ax.set_xlim(0, data["population"].max() * 1.14)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(_pop))
    return _save(fig, "05_top15_population.png")


def inflation_heatmap(matrix: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 5.6))
    sns.heatmap(matrix, cmap="RdYlGn_r", center=0, linewidths=0.3, ax=ax,
                cbar_kws={"label": "Inflation % (clipped ±30)"})
    ax.set_title("Consumer-price inflation - top 20 economies (2000-2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("")
    ax.tick_params(axis="y", labelsize=8)
    return _save(fig, "06_inflation_heatmap.png")


def unemployment_bar(top: pd.DataFrame) -> Path:
    data = top.sort_values("unemployment")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    colors = [RED if v > 10 else GOLD if v > 6 else GREEN for v in data["unemployment"]]
    ax.barh(data["country"], data["unemployment"], color=colors)
    ax.axvline(6.0, color="black", linestyle="--", linewidth=1,
               label="global approx. benchmark (6%)")
    ax.set_title("Latest unemployment rate - top 15 by GDP")
    ax.set_xlabel("% of labour force")
    ax.legend()
    return _save(fig, "07_unemployment.png")


def cagr_quadrant(c: pd.DataFrame) -> Path:
    data = c[c["gdp_per_capita"] > 0].copy()
    fig, ax = plt.subplots(figsize=(9, 5.2))
    med_pc = data["gdp_per_capita"].median()
    med_cg = data["cagr_pct"].median()
    ax.scatter(data["gdp_per_capita"], data["cagr_pct"], s=24, alpha=0.6,
               c=data["cagr_pct"], cmap="RdYlGn", edgecolor="grey", linewidth=0.4)
    ax.set_xscale("log")
    ax.axhline(med_cg, color="black", linewidth=0.8, linestyle="--")
    ax.axvline(med_pc, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("25-year GDP growth vs wealth (quadrants = growth club / stagnation)")
    ax.set_xlabel("GDP per capita (US$, log)")
    ax.set_ylabel("GDP CAGR 2000-latest %")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    for _, row in data.nlargest(8, "cagr_pct").iterrows():
        ax.annotate(row["country"], (row["gdp_per_capita"], row["cagr_pct"]),
                    fontsize=7, xytext=(4, 4), textcoords="offset points")
    return _save(fig, "08_cagr_quadrant.png")


def inflation_vs_unemployment(inf: pd.DataFrame, une: pd.DataFrame) -> Path:
    """Phillips-style scatter: latest inflation vs unemployment."""
    merged = inf.merge(une, on=["iso3", "country"], suffixes=("_inf", "_une"))
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(merged["unemployment"], merged["inflation"], s=26, alpha=0.7,
               color=ACCENT, edgecolor="grey", linewidth=0.4)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Latest inflation vs unemployment across countries")
    ax.set_xlabel("Unemployment %")
    ax.set_ylabel("Inflation %")
    for _, row in merged.nlargest(3, "inflation").iterrows():
        ax.annotate(row["country"], (row["unemployment"], row["inflation"]),
                    fontsize=7, xytext=(4, 4), textcoords="offset points")
    return _save(fig, "09_inflation_vs_unemployment.png")


# -------------------------------------------------------------- interactive


def gdp_map_html(pc: pd.DataFrame) -> Path:
    import plotly.express as px
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    data = pc.dropna(subset=["gdp_per_capita"])
    fig = px.choropleth(
        data, locations="iso3", locationmode="ISO-3",
        color="gdp_per_capita", hover_name="country",
        hover_data={"gdp_per_capita": ":,.0f", "gdp_usd": ":,.0f",
                    "region": True, "value_year": True},
        color_continuous_scale="Viridis",
        title="GDP per capita by country (latest year, US$ log colour)")
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0),
                      coloraxis_colorbar_title="US$")
    fig.update_coloraxes(colorbar=dict(thicknessmode="pixels", thickness=14))
    path = CHART_DIR / "10_interactive_gdp_map.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def trends_html(wide: pd.DataFrame) -> Path:
    import plotly.graph_objects as go
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig = go.Figure()
    for col in wide.columns:
        fig.add_trace(go.Scatter(x=wide.index, y=wide[col], mode="lines+markers",
                                 name=col))
    fig.update_layout(title="Real GDP growth by major economy (hover to compare)",
                      xaxis_title="Year", yaxis_title="GDP growth %",
                      hovermode="x unified", height=520)
    path = CHART_DIR / "11_interactive_growth_trends.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def make_all(top, reg, wide, bubble, pop, infl, une, cagr, inf_latest, pc) -> list[Path]:
    return [
        top_gdp_bar(top),
        region_share_bar(reg),
        growth_lines(wide),
        bubble_scatter(bubble),
        population_bar(pop),
        inflation_heatmap(infl),
        unemployment_bar(une),
        cagr_quadrant(cagr),
        inflation_vs_unemployment(inf_latest, une),
        gdp_map_html(pc),
        trends_html(wide),
    ]
