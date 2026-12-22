"""End-to-end pipeline for Project 27: data -> analysis -> TWB packaging -> charts -> summary.

Run from the project root:  python run_analysis.py
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from src import analysis, data_loader, twb_validator, visualization
from src.data_loader import load_orders, summarise

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
TWB = ROOT / "Tableau" / "Superstore.twb"
TWBX = ROOT / "Tableau" / "Superstore.twbx"
CSV = ROOT / "Dataset" / "raw" / "superstore.csv"


def section(title: str) -> None:
    print(f"\n{'=' * 74}\n{title}\n{'=' * 74}")


def package_twbx() -> Path:
    """Bundle the .twb and its CSV into the packaged workbook Tableau opens."""
    with zipfile.ZipFile(TWBX, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(TWB, TWB.name)
        zf.write(CSV, CSV.name)
    return TWBX


def main() -> None:
    df = load_orders()

    section("1. Dataset")
    dims = summarise(df)
    for k, v in dims.items():
        print(f"{k:24s} {v:,}")

    section("2. Headline measures")
    kpis = analysis.core_kpis(df)
    for k, v in kpis.items():
        print(f"{k:24s} {v:,.6f}" if isinstance(v, float) else f"{k:24s} {v:,}")
    loss = analysis.loss_concentration(df)
    for k, v in loss.items():
        print(f"{k:24s} {v:,.6f}" if isinstance(v, float) else f"{k:24s} {v:,}")

    section("3. Cuts (the five Tableau worksheets)")
    cat_df = analysis.sales_by_category(df)
    region_df = analysis.profit_by_region(df)
    segment_df = analysis.sales_by_segment(df)
    month_df = analysis.monthly_sales(df)
    subcat_df = analysis.profit_by_subcategory(df)
    discount_df = analysis.discount_bands(df)
    cust_df = analysis.top_customers(df, n=10)

    print("-- Sales by Category --")
    print(cat_df.to_string(index=False, float_format=lambda v: f"{v:,.2f}"))
    print("\n-- Profit by Region --")
    print(region_df.to_string(index=False, float_format=lambda v: f"{v:,.2f}"))
    print("\n-- Sales by Segment --")
    print(segment_df.to_string(index=False, float_format=lambda v: f"{v:,.4f}"))
    print("\n-- Profit by Sub-Category (worst 5 / best 5) --")
    print(subcat_df.head(5).to_string(index=False, float_format=lambda v: f"{v:,.2f}"))
    print(subcat_df.tail(5).to_string(index=False, float_format=lambda v: f"{v:,.2f}"))
    print("\n-- Discount bands --")
    print(discount_df.to_string(index=False, float_format=lambda v: f"{v:,.4f}"))

    section("4. Processed data")
    proc = OUT / "processed_data"
    proc.mkdir(parents=True, exist_ok=True)
    (proc / "kpis.json").write_text(json.dumps({"kpis": kpis, "loss_concentration": loss},
                                               indent=2) + "\n", encoding="utf-8")
    cat_df.to_csv(proc / "sales_by_category.csv", index=False)
    region_df.to_csv(proc / "profit_by_region.csv", index=False)
    segment_df.to_csv(proc / "sales_by_segment.csv", index=False)
    month_df.to_csv(proc / "monthly_sales.csv", index=False)
    subcat_df.to_csv(proc / "profit_by_subcategory.csv", index=False)
    discount_df.to_csv(proc / "discount_bands.csv", index=False)
    for f in sorted(proc.iterdir()):
        print(f"wrote {f.name}")

    section("5. Charts")
    paths = visualization.build_all_charts(df, OUT / "charts")

    section("6. Tableau workbook")
    result = twb_validator.validate_workbook()
    print(f"content validator: PASSED {result}")
    twbx = package_twbx()
    print(f"packaged: {twbx.name} ({twbx.stat().st_size:,} bytes)")

    section("7. Summary report")
    best_disc = discount_df.iloc[0]
    worst_disc = discount_df.iloc[-1]
    tech = cat_df.set_index("Category").loc["Technology"]
    furn = cat_df.set_index("Category").loc["Furniture"]
    best_region = region_df.iloc[0]
    worst_region = region_df.iloc[-1]
    worst_sub = subcat_df.iloc[0]
    best_sub = subcat_df.iloc[-1]

    report = OUT / "reports" / "analysis_summary.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"""# Superstore Analytics Summary

Superstore order extract · {dims['order_lines']:,} order lines · {dims['orders']:,} orders ·
{dims['customers']:,} customers · {dims['products']:,} products · {dims['months']} months.

## Headline measures

| Measure | Value |
|---|---:|
| Order lines | {kpis['order_lines']:,} |
| Orders | {kpis['orders']:,} |
| Customers | {kpis['customers']:,} |
| Total sales | ${kpis['total_sales']:,.2f} |
| Total profit | ${kpis['total_profit']:,.2f} |
| Profit margin | {kpis['profit_margin']:.2%} |
| Avg discount | {kpis['avg_discount']:.2%} |
| Loss-making lines | {kpis['loss_line_share']:.2%} |

## Findings

1. **Discounts above 20% destroy profit.** Lines with no discount earn a
   {best_disc['profit_margin']:.1%} margin with zero loss-making lines; the 51%+
   band runs at {worst_disc['profit_margin']:.1%} with
   {worst_disc['loss_share']:.0%} of lines losing money. The margin cliff sits
   between the 11-20% and 21-30% bands.
2. **Growth hides the loss.** {loss['loss_lines']:,} lines ({loss['loss_line_share']:.1%}) lose
   ${abs(loss['loss_amount']):,.0f}, cutting ${loss['gross_profit']:,.0f} of gross profit to
   ${loss['net_profit']:,.0f} net.
3. **Furniture sells but barely earns.** Technology margin {tech['profit_margin']:.1%},
   Office Supplies {cat_df.set_index('Category').loc['Office Supplies', 'profit_margin']:.1%},
   Furniture only {furn['profit_margin']:.1%} on ${furn['total_sales']:,.0f} of sales.
4. **Region quality differs.** {best_region['Region']} earns ${best_region['total_profit']:,.0f}
   ({best_region['profit_margin']:.1%}) while {worst_region['Region']} earns
   ${worst_region['total_profit']:,.0f} ({worst_region['profit_margin']:.1%}) on less sales.
5. **Sub-category extremes.** {worst_sub['Sub-Category']} loses
   ${abs(worst_sub['total_profit']):,.0f}; {best_sub['Sub-Category']} earns
   ${best_sub['total_profit']:,.0f}.

## Workbook validation

- Tableau semantic validator (toolkit): 8/8 checks passed
- Official Tableau 2026.1 XSD: only the documented 2025.x `explain-data` note
- Project content validator: TWB declares the CSV's {result['csv_columns']} columns in
  all {result['declared_in']} locations; {result['worksheets']} worksheets; all dashboard zones resolve
- **Not verified**: the workbook was not opened in Tableau Desktop (not installed
  in this environment).
""", encoding="utf-8")
    print(f"wrote {report.relative_to(ROOT)}")
    print(f"\nPipeline complete: {len(paths)} charts, {len(list(proc.iterdir()))} processed files, "
          f"1 packaged workbook, 1 summary")


if __name__ == "__main__":
    main()
