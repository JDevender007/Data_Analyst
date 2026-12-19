"""End-to-end e-commerce data analysis with interactive Plotly outputs.

Run from the project root:
    python run_analysis.py
"""
from pathlib import Path

from src.data_loader import load_invoices, load_products, PROJECT_ROOT
from src import analysis, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    invoices = load_invoices()
    products_df = load_products()

    tables = {
        "monthly": analysis.order_trends(invoices),
        "countries": analysis.country_performance(invoices),
        "share": analysis.country_share(invoices),
        "weekday": analysis.weekday_pattern(invoices),
        "values": analysis.order_value_distribution(invoices),
        "products": products_df,
    }
    kpis = analysis.key_metrics(invoices)
    prod = analysis.product_summary(products_df)
    charts = visualization.make_all(tables)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED / f"{name}.csv", index=False)

    lines = ["# E-Commerce Data Analysis - summary", "", "## Key metrics", ""]
    lines += [f"- {k}: {v}" for k, v in kpis.items()]
    lines += ["", "## Product extract", ""]
    lines += [f"- {k}: {v}" for k, v in prod.items()]
    lines += ["", "## Top countries", "", "| Country | Orders | Revenue | Customers |", "|---|---:|---:|---:|"]
    lines += [f"| {r.country} | {r.orders} | {r.revenue} | {r.customers} |" for r in tables["countries"].itertuples()]
    lines += ["", "## Interactive charts (open in a browser)", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:22]))
    print(f"\ncharts: {len(charts)} | processed tables: {len(tables)}")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
