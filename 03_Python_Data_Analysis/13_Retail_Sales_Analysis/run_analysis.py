"""End-to-end retail sales analysis (Superstore extract).

Run from the project root:
    python run_analysis.py
"""
from pathlib import Path

from src.data_loader import load_raw, PROJECT_ROOT
from src import analysis, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_raw()
    tables = {
        "monthly": analysis.monthly_trend(df),
        "categories": analysis.category_performance(df),
        "subcategories": analysis.subcategory_profit(df),
        "regions": analysis.region_performance(df),
        "discount": analysis.discount_impact(df),
        "products": analysis.top_products(df),
        "segments": analysis.segment_mix(df),
        "shipmodes": analysis.ship_mode_profile(df),
    }
    kpis = analysis.key_metrics(df)
    charts = visualization.make_all(tables, df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(PROCESSED / f"{name}.csv", index=False)

    worst = tables["subcategories"].head(3)
    lines = ["# Retail Sales Analysis - summary", "", "## Key metrics", ""]
    lines += [f"- {k}: {v}" for k, v in kpis.items()]
    lines += ["", "## Worst sub-categories by profit", "", "| Sub-category | Profit | Margin % |", "|---|---:|---:|"]
    lines += [f"| {r._0} | {r.profit} | {r.margin_pct} |" for r in worst.itertuples(index=False)]
    lines += ["", "## Discount impact", "", "| Band | Rows | Sales | Profit | Margin % |", "|---|---:|---:|---:|---:|"]
    lines += [f"| {r.discount_band} | {r.rows} | {r.sales} | {r.profit} | {r.margin_pct} |"
              for r in tables["discount"].itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:26]))
    print(f"\ncharts: {len(charts)} | tables: {len(tables)}")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
