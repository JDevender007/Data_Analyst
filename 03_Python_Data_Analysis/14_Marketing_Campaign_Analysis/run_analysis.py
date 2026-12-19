"""End-to-end marketing campaign analysis.

Run from the project root:
    python run_analysis.py
"""
from src.data_loader import load_raw, PROJECT_ROOT
from src import analysis, stats, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_raw()
    funnel = analysis.overall_funnel(df)
    tables = {
        "channels": analysis.channel_summary(df),
        "monthly": analysis.monthly_campaign(df),
        "previous": analysis.previous_outcome(df),
        "effort": analysis.campaign_effort(df),
        "duration": analysis.duration_profile(df),
        "jobs": analysis.conversion_by(df, "job", min_rows=100),
    }
    tests = stats.test_all(df, ["contact", "poutcome", "month", "job", "campaign_band", "housing", "loan"])
    dur = stats.duration_test(df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    df[["subscribed", "duration_min"]].to_csv(PROCESSED / "duration_raw.csv", index=False)
    for name, table in tables.items():
        table.to_csv(PROCESSED / f"{name}.csv", index=False)
    tests.to_csv(PROCESSED / "tests.csv", index=False)

    charts = visualization.make_all(tables, funnel, tests)

    lines = ["# Marketing Campaign Analysis - summary", "", "## Funnel", ""]
    lines += [f"- {k}: {v}" for k, v in funnel.items()]
    lines += ["", "## Chi-square tests (target: subscription)",
              "", "| Factor | chi2 | p-value | Significant | Cramer's V |", "|---|---:|---:|---|---:|"]
    lines += [f"| {r.factor} | {r.chi2} | {r.p_value:.3g} | {r.significant} | {r.cramers_v} |"
              for r in tests.itertuples()]
    lines += ["", "## Call duration (descriptive)", ""]
    lines += [f"- {k}: {v}" for k, v in dur.items()]
    lines += ["", "## Conversion by channel", "", "| Channel | Customers | Converted | Conversion % |", "|---|---:|---:|---:|"]
    lines += [f"| {r.contact} | {r.customers} | {r.converted} | {r.conversion_pct} |"
              for r in tables["channels"].itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:30]))
    print(f"\ncharts: {len(charts)}")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
