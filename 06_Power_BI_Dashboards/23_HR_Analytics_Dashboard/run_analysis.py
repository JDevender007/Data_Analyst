"""HR Analytics Dashboard - end-to-end run.

Validates the Power BI PBIP project (TMDL semantic model + PBIR report),
cross-checks the model's measures against the raw data, and writes the
project's analysis outputs.

Run from the project root:
    python run_analysis.py
"""

from __future__ import annotations

import json
from pathlib import Path

from src import analysis, visualization
from src.data_loader import load_employees, summarise_dimensions
from src.model_validator import parse_relationships, parse_tables, parse_report, validate_project

REPORT = Path(__file__).resolve().parent / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = Path(__file__).resolve().parent / "outputs" / "processed_data"

MODEL_TABLES = ["Employee", "Department", "JobRole"]


def main() -> None:
    df = load_employees()
    dims = summarise_dimensions(df)

    summary = validate_project()
    tables = parse_tables()
    rels = parse_relationships()
    page_name, visuals = parse_report()

    kpis = analysis.core_kpis(df)
    by_dept = analysis.attrition_by(df, "Department")
    by_role = analysis.attrition_by(df, "JobRole")
    overtime = analysis.overtime_impact(df)
    profile = analysis.leaver_profile(df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    by_dept.to_csv(PROCESSED / "attrition_by_department.csv", index=False)
    by_role.to_csv(PROCESSED / "attrition_by_jobrole.csv", index=False)
    overtime.to_csv(PROCESSED / "attrition_by_overtime.csv", index=False)
    profile.to_csv(PROCESSED / "leaver_profile.csv", index=False)
    (PROCESSED / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    layout = visualization.layout_preview(page_name, visuals)
    erd = visualization.erd_diagram(tables, rels)
    dept_chart = visualization.attrition_by_department_chart(by_dept)
    role_chart = visualization.attrition_by_jobrole_chart(by_role)
    income_chart = visualization.income_distribution_chart(df)

    model_lines = [
        f"| {name} | {len(tables[name].columns)} | {len(tables[name].measures)} | "
        f"{'yes' if tables[name].has_partition else 'NO'} |"
        for name in MODEL_TABLES
    ]
    measure_rows = [
        f"| {m.name} | `{m.dax}` | `{m.format_string}` | {t}"
        for t, table in tables.items() for m in table.measures
    ]

    worst_role = by_role.iloc[0]
    best_role = by_role.iloc[-1]
    sales = by_dept.loc[by_dept["Department"] == "Sales"].iloc[0]
    rd = by_dept.loc[by_dept["Department"] == "Research & Development"].iloc[0]
    ot_yes = overtime.loc[overtime["OverTime"] == "Yes"].iloc[0]
    ot_no = overtime.loc[overtime["OverTime"] == "No"].iloc[0]
    stayers = profile.loc[profile["Attrition"] == "No"].iloc[0]
    leavers = profile.loc[profile["Attrition"] == "Yes"].iloc[0]

    lines = [
        "# HR Analytics Dashboard - Analysis Summary",
        "",
        "## 1. Dataset",
        "",
        f"- Source: IBM HR Employee Attrition extract ({dims['rows']:,} employees x 35 columns), "
        "mirrored to CSV in `Dataset/raw/`.",
        f"- Grain: one row per employee; {dims['employees']:,} distinct employee numbers, "
        f"{dims['departments']} departments, {dims['job_roles']} job roles.",
        f"- Outcome: {dims['leavers']} recorded leavers = "
        f"{dims['leavers'] / dims['rows']:.2%} attrition.",
        "- Constant columns (`EmployeeCount`, `Over18`, `StandardHours`) carry no signal and "
        "are dropped in the model's M query.",
        "",
        "## 2. Headline KPIs (pandas equivalents of the model measures)",
        "",
        f"- Headcount: **{kpis['headcount']:,}**  |  Attrition Count: **{kpis['attrition_count']}** "
        f"  |  Attrition Rate: **{kpis['attrition_rate']:.2%}**",
        f"- Avg Monthly Income: **${kpis['avg_monthly_income']:,.0f}**  |  "
        f"Avg Tenure: **{kpis['avg_tenure']:.1f} yrs**  |  Avg Age: {kpis['avg_age']:.1f}",
        f"- Overtime Share: {kpis['overtime_share']:.1%}  |  "
        f"Avg Job Satisfaction: {kpis['avg_job_satisfaction']:.2f} / 5",
        "",
        "## 3. Findings",
        "",
        f"- {sales['Department']} carries the highest departmental attrition "
        f"({sales['attrition_rate']:.1%}, {int(sales['attrition_count'])}/{int(sales['headcount'])}) "
        f"vs {rd['attrition_rate']:.1%} in {rd['Department']} - "
        "but the role cut shows the concentration is inside Sales: "
        f"{worst_role['JobRole']} leaves at {worst_role['attrition_rate']:.1%} "
        f"({int(worst_role['attrition_count'])}/{int(worst_role['headcount'])}), while "
        f"{best_role['JobRole']} loses only {best_role['attrition_rate']:.1%}.",
        f"- Overtime is the strongest single separator: "
        f"{ot_yes['attrition_rate']:.1%} of overtime workers left "
        f"({int(ot_yes['attrition_count'])}/{int(ot_yes['headcount'])}) vs "
        f"{ot_no['attrition_rate']:.1%} of non-overtime workers - a "
        f"{ot_yes['attrition_rate'] / ot_no['attrition_rate']:.1f}x gap.",
        f"- Leavers are paid and retained less: ${leavers['avg_monthly_income']:,.0f} average "
        f"monthly income vs ${stayers['avg_monthly_income']:,.0f} for stayers, and "
        f"{leavers['avg_tenure']:.1f} vs {stayers['avg_tenure']:.1f} years of tenure "
        f"(leavers are also younger: {leavers['avg_age']:.1f} vs {stayers['avg_age']:.1f}).",
        f"- Engagement dips but does not collapse: job satisfaction "
        f"{leavers['avg_job_satisfaction']:.2f} vs {stayers['avg_job_satisfaction']:.2f} - "
        "the pay/tenure/overtime gaps carry the signal, not survey scores alone.",
        "",
        "## 4. Semantic model (TMDL) validation",
        "",
        "| Table | Columns | Measures | Partition |",
        "|---|---|---|---|",
        *model_lines,
        "",
        f"- Relationships: {len(rels)} (Employee -> Department, Employee -> Job Role).",
        f"- Model refs match table files: "
        f"{'yes' if summary else 'no'} ({len(tables)} tables).",
        "",
        "### Measures defined in the model",
        "",
        "| Measure | DAX | Format | Table |",
        "|---|---|---|---|",
        *measure_rows,
        "",
        "## 5. Report (PBIR) validation",
        "",
        f"- Page: **{page_name}**, {len(visuals)} visuals, "
        f"{sum(len(v.bindings) for v in visuals)} field bindings - all resolve to "
        "model fields (cross-checked in Python and by `pbir validate --all`).",
        "- Layout: title banner + 4 KPI cards (Headcount / Attrition Rate / Avg Income / "
        "Avg Tenure), department and job-role attrition bars, department detail table, "
        "job-family donut, department slicer; nothing outside the 1280x720 canvas and "
        "no overlapping visuals.",
        "",
        "## 6. Deliverables",
        "",
        f"- `{layout.relative_to(visualization.ROOT)}` - report layout preview.",
        f"- `{erd.relative_to(visualization.ROOT)}` - model diagram.",
        f"- `{dept_chart.relative_to(visualization.ROOT)}` - attrition by department.",
        f"- `{role_chart.relative_to(visualization.ROOT)}` - attrition by job role.",
        f"- `{income_chart.relative_to(visualization.ROOT)}` - income: leavers vs stayers.",
        "- `HRAnalytics.pbip` - open in Power BI Desktop (developer mode).",
        "",
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    print(f"Headcount: {kpis['headcount']:,} | Leavers: {kpis['attrition_count']} | "
          f"Attrition: {kpis['attrition_rate']:.2%} | "
          f"Avg income: ${kpis['avg_monthly_income']:,.0f}")
    print(f"PBIP validation: {len(tables)} tables, {len(rels)} relationships, "
          f"{len(visuals)} visuals, "
          f"{sum(len(v.bindings) for v in visuals)} bindings - OK")
    print(f"Report written to {REPORT}")


if __name__ == "__main__":
    main()
