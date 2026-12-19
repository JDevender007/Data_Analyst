"""End-to-end A/B test analysis (Cookie Cats gate experiment).

Run from the project root:
    python run_analysis.py
"""
from src.data_loader import load_data, group_sizes, PROJECT_ROOT
from src import analysis, stats, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_data()
    sizes = group_sizes(df)

    srm = stats.srm_check(df)
    test_1 = stats.two_proportion_test(df, "retention_1")
    test_7 = stats.two_proportion_test(df, "retention_7")
    power = stats.power_analysis(df, "retention_7")
    mw = stats.rounds_test(df)
    rounds = stats.gamerounds_summary(df)
    profile = analysis.group_profile(df)
    bands = analysis.retention_by_rounds_band(df)
    outliers = analysis.rounds_outliers(df)

    charts = visualization.make_all(
        df, sizes, bands,
        (test_7["ci95_diff_pp"], test_7["absolute_diff_pp"], test_7["p_value"]),
        test_7["control_rate"], power["n_per_arm"],
    )

    PROCESSED.mkdir(parents=True, exist_ok=True)
    profile.to_csv(PROCESSED / "group_profile.csv", index=False)
    bands.to_csv(PROCESSED / "retention_by_rounds.csv", index=False)
    outliers.to_csv(PROCESSED / "rounds_outliers.csv", index=False)

    lines = ["# A/B Testing Analysis - summary", "",
             "## Experiment", "- Control: gate_30 (status quo) | Treatment: gate_40",
             f"- Players: {len(df):,} (control {sizes['gate_30']:,} / treatment {sizes['gate_40']:,})", "",
             "## Sample ratio mismatch (SRM) check", ""]
    lines += [f"- {k}: {v}" for k, v in srm.items()]
    for title, res in (("1-day retention", test_1), ("7-day retention", test_7)):
        lines += ["", f"## {title}", ""]
        lines += [f"- {k}: {v}" for k, v in res.items()]
    lines += ["", "## Power analysis (7-day retention)", ""]
    lines += [f"- {k}: {v}" for k, v in power.items()]
    lines += ["", "## Game rounds", "", "| group | count | mean | median | max |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {r.version} | {r.count} | {r.mean} | {r.median} | {r.max} |" for r in rounds.itertuples()]
    lines += ["", f"- Mann-Whitney: U = {mw['u_stat']}, p = {mw['p_value']} (significant: {mw['significant']})"]
    lines += ["", "## Extreme players", ""]
    lines += [f"- user {r.userid}: {r.sum_gamerounds:,} rounds" for r in outliers.head(3).itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nreport: {REPORT}")


if __name__ == "__main__":
    main()
