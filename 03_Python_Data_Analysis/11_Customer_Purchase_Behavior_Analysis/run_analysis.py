"""End-to-end customer purchase behaviour analysis.

Run from the project root:
    python run_analysis.py

Pipeline: load -> clean -> customer table -> RFM -> tables -> charts -> report.
"""
from pathlib import Path

from src.data_loader import load_raw, PROJECT_ROOT
from src.data_cleaning import clean_orders
from src import analysis, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    raw = load_raw()
    orders, log = clean_orders(raw)
    customers = analysis.customer_table(orders)
    rfm = analysis.rfm_scores(customers)

    tables = {
        "orders_dist": analysis.orders_per_customer(customers),
        "monthly": analysis.revenue_by_month(orders),
        "states": analysis.top_states(customers),
        "categories": analysis.category_revenue(orders),
        "segments": analysis.segment_summary(rfm),
    }
    kpis = analysis.key_metrics(orders, customers)

    charts = visualization.make_all(orders, customers, rfm, tables)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    customers.to_csv(PROCESSED / "customers.csv", index=False)
    rfm.to_csv(PROCESSED / "rfm.csv", index=False)
    orders.to_csv(PROCESSED / "orders_clean.csv", index=False)

    lines = ["# Customer Purchase Behaviour - analysis summary", "", "## Cleaning log", ""]
    lines += [f"- {k}: {v}" for k, v in log.items()]
    lines += ["", "## Key metrics", ""]
    lines += [f"- {k}: {v}" for k, v in kpis.items()]
    lines += ["", "## RFM segments", "", "| Segment | Customers | Avg monetary | Avg recency (days) |",
              "|---|---:|---:|---:|"]
    lines += [f"| {r.segment} | {r.customers} | {r.avg_monetary} | {r.avg_recency_days} |"
              for r in tables["segments"].itertuples()]
    lines += ["", "## Top categories", "", "| Category | Orders | Revenue |", "|---|---:|---:|"]
    lines += [f"| {r.main_category} | {r.orders} | {r.revenue} |" for r in tables["categories"].itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    print("\n".join(lines[:24]))
    print(f"\ncharts: {len(charts)} | processed files: 3")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
