"""COVID-19 Data Visualization - end-to-end run.

Run from the project root:
    python run_analysis.py
"""
from src import analysis, visualization
from src.data_loader import load_data, PROJECT_ROOT

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_data()
    world = analysis.world_daily(df)
    totals = analysis.country_totals(df)
    tops_cases = analysis.top_countries(df, "cases", 15)
    tops_deaths = analysis.top_countries(df, "deaths", 15)
    traj = analysis.top_trajectories(df, 10)
    cont = analysis.continent_totals(df)
    matrix = analysis.monthly_matrix(df, 15)
    cfr = analysis.cfr_table(df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    totals.to_csv(PROCESSED / "country_totals.csv", index=False)
    world.to_csv(PROCESSED / "world_daily.csv", index=False)
    cont.to_csv(PROCESSED / "continent_totals.csv", index=False)

    charts = visualization.make_all(world, tops_cases, tops_deaths, traj,
                                    cont, matrix, totals, cfr)

    last = world.iloc[-1]
    top_c = totals.iloc[0]
    worst_cfr = cfr.iloc[0]
    best_pm = totals.sort_values("cases_per_million", ascending=False).iloc[0]
    lines = [
        "# COVID-19 Data Visualization - summary", "",
        f"- period: {df['date'].min().date()} -> {df['date'].max().date()}",
        f"- countries: {df['location'].nunique()} | rows: {len(df):,}",
        f"- global cases: {last['cumulative_cases']:,.0f} | global deaths: "
        f"{last['cumulative_deaths']:,.0f} "
        f"(CFR {last['cumulative_deaths']/last['cumulative_cases']*100:.2f}%)", "",
        "## Top 5 countries by cases", "",
        "| Country | Cases | Deaths | CFR % | Cases/M |", "|---|---:|---:|---:|---:|",
    ]
    lines += [f"| {r.location} | {r.cases:,.0f} | {r.deaths:,.0f} | {r.cfr_pct} | "
              f"{r.cases_per_million:,.0f} |" for r in tops_cases.head(5).itertuples()]
    lines += ["", "## Continents", "",
              "| Continent | Cases | Share % |", "|---|---:|---:|"]
    lines += [f"| {r.continent} | {r.cases:,.0f} | {r.case_share_pct} |"
              for r in cont.itertuples()]
    lines += ["", f"- highest CFR (min 10k cases): **{worst_cfr['location']}** "
              f"({worst_cfr['cfr_pct']}%)",
              f"- most cases per million: **{best_pm['location']}** "
              f"({best_pm['cases_per_million']:,.0f})", "",
              "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nreport: {REPORT}")


if __name__ == "__main__":
    main()
