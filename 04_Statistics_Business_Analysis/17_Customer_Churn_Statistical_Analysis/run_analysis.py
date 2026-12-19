"""End-to-end customer churn statistical analysis (IBM Telco).

Run from the project root:
    python run_analysis.py
"""
from src.data_loader import load_data, PROJECT_ROOT
from src import analysis, stats, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_data()
    kpis = analysis.key_metrics(df)
    tables = {
        "contract": analysis.churn_by(df, "Contract"),
        "internet": analysis.churn_by(df, "InternetService"),
        "payment": analysis.churn_by(df, "PaymentMethod"),
        "tenure_band": analysis.tenure_profile(df),
    }
    tests = stats.test_all(df, ["Contract", "InternetService", "PaymentMethod",
                                "PaperlessBilling", "Partner", "Dependents", "SeniorCitizen"])
    charges = stats.charges_test(df)
    tenure = stats.tenure_test(df)
    model = stats.logistic_model(df)
    corr = analysis.correlations_with_churn(df)
    num = analysis.numeric_summary(df)

    charts = visualization.make_all(tables, tests, model, df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED / f"{name}.csv", index=False)
    tests.to_csv(PROCESSED / "tests.csv", index=False)
    model.to_csv(PROCESSED / "logistic_model.csv")

    lines = ["# Customer Churn Statistical Analysis - summary", "", "## Key metrics", ""]
    lines += [f"- {k}: {v}" for k, v in kpis.items()]
    lines += ["", "## Chi-square tests (target: churn)", "",
              "| Factor | chi2 | p-value | Significant | Cramer's V |", "|---|---:|---:|---|---:|"]
    lines += [f"| {r.factor} | {r.chi2} | {r.p_value} | {r.significant} | {r.cramers_v} |" for r in tests.itertuples()]
    lines += ["", "## Monthly charges (Welch t-test)", ""]
    lines += [f"- {k}: {v}" for k, v in charges.items()]
    lines += ["", "## Tenure (Mann-Whitney)", ""]
    lines += [f"- {k}: {v}" for k, v in tenure.items()]
    lines += ["", "## Correlations with churn", ""]
    lines += [f"- {k}: {v}" for k, v in corr.items()]
    lines += ["", "## Logistic regression (churn ~ tenure + charges + contract)", "",
              f"- pseudo R²: {model.attrs['pseudo_r2']}", "",
              "| Term | Odds ratio | p-value |", "|---|---:|---:|"]
    lines += [f"| {r.Index} | {r.odds_ratio} | {r.p_value} |" for r in model.itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:30]))
    print(f"\ncharts: {len(charts)}")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
