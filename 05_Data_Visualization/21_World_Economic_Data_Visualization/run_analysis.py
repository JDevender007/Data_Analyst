"""World Economic Data Visualization - end-to-end run.

Run from the project root:
    python run_analysis.py
"""
from src import analysis, visualization
from src.data_loader import PROJECT_ROOT, INDICATORS

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"

MAJOR = ["USA", "CHN", "IND", "DEU", "JPN", "BRA"]


def main() -> None:
    top = analysis.top_gdp(15)
    reg = analysis.region_share()
    wide = analysis.growth_series(MAJOR)
    bubble = analysis.bubble_frame()
    pop = analysis.top_population(15)
    infl = analysis.inflation_heatmap(20)
    une = analysis.unemployment_latest(15)
    cagr = analysis.cagr_frame()
    from src.data_loader import latest_values
    inf_latest = latest_values("inflation")
    pc = analysis.gdp_per_capita()

    PROCESSED.mkdir(parents=True, exist_ok=True)
    top.to_csv(PROCESSED / "top_gdp.csv", index=False)
    reg.to_csv(PROCESSED / "region_share.csv", index=False)
    pc.to_csv(PROCESSED / "gdp_per_capita.csv", index=False)
    cagr.to_csv(PROCESSED / "cagr_2000_latest.csv", index=False)

    charts = visualization.make_all(top, reg, wide, bubble, pop, infl, une,
                                    cagr, inf_latest, pc)

    world_gdp = reg["gdp"].sum()
    t1, t2 = top.iloc[0], top.iloc[1]
    fastest = cagr.nlargest(3, "cagr_pct")
    lines = [
        "# World Economic Data Visualization - summary", "",
        f"- source: World Bank API v2 ({len(INDICATORS)} indicators, "
        f"2000-2024, fetched by Scripts/fetch_worldbank.py)",
        f"- countries: {pc.shape[0]} with GDP + population",
        f"- global GDP (sum of latest country values): ${world_gdp:,.0f}", "",
        "## Top 5 economies", "",
        "| Country | GDP | Region | GDP/capita |", "|---|---:|---|---:|",
    ]
    lines += [f"| {r.country} | {_money(r.gdp_usd)} | {r.region} | "
              f"${r.gdp_per_capita:,.0f} |"
              for r in top.head(5).merge(pc[["iso3", "gdp_per_capita"]],
                                         on="iso3").itertuples()]
    lines += ["", "## Regions", "",
              "| Region | GDP share % | Countries |", "|---|---:|---:|"]
    lines += [f"| {r.region} | {r.share_pct} | {r.countries} |"
              for r in reg.itertuples()]
    lines += ["", f"- #1: **{t1['country']}** ({_money(t1['gdp_usd'])}) vs "
              f"#2 {t2['country']} ({_money(t2['gdp_usd'])})",
              f"- fastest 25-year growers: "
              + ", ".join(f"**{r.country}** ({r.cagr_pct:.1f}%)"
                          for r in fastest.itertuples()), "",
              "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nreport: {REPORT}")


def _money(x: float) -> str:
    if x >= 1e12:
        return f"${x/1e12:.2f}T"
    if x >= 1e9:
        return f"${x/1e9:.0f}B"
    return f"${x/1e6:.0f}M"


if __name__ == "__main__":
    main()
