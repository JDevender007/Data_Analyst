"""End-to-end pipeline for Project 26: star schema -> measures -> charts -> summary.

Run from the project root:  python run_analysis.py
"""

from __future__ import annotations

import json
from pathlib import Path

from src import analysis, visualization
from src.data_loader import build_model, summarise_dimensions

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def section(title: str) -> None:
    print(f"\n{'=' * 74}\n{title}\n{'=' * 74}")


def main() -> None:
    model = build_model()
    lines, date = model["OrderLine"], model["Date"]
    product, region, modes = model["Product"], model["Region"], model["ShippingMode"]

    section("1. Star schema")
    dims = summarise_dimensions(lines, date, product, region, modes)
    for k, v in dims.items():
        print(f"{k:24s} {v:,}")

    section("2. Measures (DAX equivalents)")
    kpis = analysis.core_kpis(lines)
    for k, v in kpis.items():
        print(f"{k:24s} {v:,.6f}" if isinstance(v, float) else f"{k:24s} {v:,}")

    section("3. Cuts")
    shipping_df = analysis.shipping_summary(lines, modes)
    market_df = analysis.market_summary(lines, region)
    dept_df = analysis.department_summary(lines, product)
    trend_df = analysis.monthly_trend(lines, date)
    year_df = analysis.year_summary(lines, date)
    status_df = analysis.delivery_status_mix(lines)
    profit_dist = analysis.profit_distribution(lines)
    spread = analysis.late_rate_spread(lines, region)
    top_products = analysis.top_products(lines, product, n=10)

    print("-- shipping modes --")
    print(shipping_df[["Shipping Mode Key", "Scheduled Days", "order_lines",
                       "late_rate", "avg_real_days", "avg_delay_days"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- markets --")
    print(market_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\nlate-rate spread across markets: {spread['spread_pp']:.2f} pp")
    print("\n-- departments --")
    print(dept_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- years --")
    print(year_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- delivery status --")
    print(status_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- profit distribution --")
    for k, v in profit_dist.items():
        print(f"{k:24s} {v:,.6f}" if isinstance(v, float) else f"{k:24s} {v:,}")
    print("\n-- top 10 products by profit --")
    print(top_products[["Product", "Department", "total_sales", "total_profit", "profit_margin"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4f}"))

    section("4. Processed data")
    proc = OUT / "processed_data"
    proc.mkdir(parents=True, exist_ok=True)
    (proc / "kpis.json").write_text(json.dumps(kpis, indent=2) + "\n", encoding="utf-8")
    shipping_df.to_csv(proc / "shipping_summary.csv", index=False)
    market_df.to_csv(proc / "market_summary.csv", index=False)
    dept_df.to_csv(proc / "department_summary.csv", index=False)
    trend_df.to_csv(proc / "monthly_trend.csv", index=False)
    for f in sorted(proc.iterdir()):
        print(f"wrote {f.name}")

    section("5. Charts")
    paths = visualization.build_all_charts(model, OUT / "charts")

    section("6. Summary report")
    best_dept = dept_df.loc[dept_df["total_profit"].idxmax()]
    worst_dept = dept_df.loc[dept_df["total_profit"].idxmin()]
    top_market = market_df.iloc[0]
    bottom_market = market_df.iloc[-1]
    fc = shipping_df.set_index("Shipping Mode Key").loc["First Class"]
    std = shipping_df.set_index("Shipping Mode Key").loc["Standard Class"]
    peak_month = trend_df.loc[trend_df["total_sales"].idxmax()]
    low_month = trend_df.loc[trend_df["total_sales"].idxmin()]

    report = OUT / "reports" / "analysis_summary.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"""# Supply Chain Analytics Summary

DataCo order extract · {dims['order_lines']:,} order lines · {dims['orders']:,} orders ·
{dims['products']} products · {dims['regions']} regions in {dims['markets']} markets ·
{date['Date'].min().date()} → {date['Date'].max().date()}.

## Headline measures

| Measure | Value |
|---|---:|
| Order lines | {kpis['order_lines']:,} |
| Orders | {kpis['orders']:,} |
| Total sales | ${kpis['total_sales']:,.2f} |
| Total profit | ${kpis['total_profit']:,.2f} |
| Profit margin | {kpis['profit_margin']:.2%} |
| Late delivery rate | {kpis['late_delivery_rate']:.2%} |
| Avg shipping days | {kpis['avg_shipping_days']:.2f} |
| Avg delay vs promise | {kpis['avg_delay_days']:+.2f} days |

## Findings

1. **Faster shipping modes are late MORE often.** First Class promises 1 day
   and delivers late {fc['late_rate']:.1%} of the time (actual {fc['avg_real_days']:.1f} days);
   Standard Class promises 4 days and is late only {std['late_rate']:.1%}
   (actual {std['avg_real_days']:.1f} days). The late flag compares against a tight promise,
   not against slow operations - the average delay is {fc['avg_delay_days']:+.1f} day
   for First Class vs {std['avg_delay_days']:+.1f} for Standard.
2. **Latency is systemic, not regional.** Market late rates span only
   {spread['spread_pp']:.2f} percentage points ({spread['min']:.1%} - {spread['max']:.1%}) across all five markets,
   while sales range from ${bottom_market['total_sales'] / 1e6:.1f}M ({bottom_market['Market']}) to
   ${top_market['total_sales'] / 1e6:.1f}M ({top_market['Market']}). Fixing one region would not move the metric.
3. **Profit is carried by a minority of lines.** {profit_dist['loss_line_share']:.1%} of order lines
   lose money: ${profit_dist['loss_amount']:,.0f} of losses against
   ${profit_dist['gross_profit']:,.0f} of gross profit, leaving ${profit_dist['net_profit']:,.0f} net.
4. **Department concentration.** The best department by profit is
   **{best_dept['Department']}** (${best_dept['total_profit']:,.0f}, margin
   {best_dept['profit_margin']:.1%}); the worst is **{worst_dept['Department']}**
   (${worst_dept['total_profit']:,.0f}, margin {worst_dept['profit_margin']:.1%}).
5. **Seasonality is mild.** The strongest month is {peak_month['Year Month']}
   (${peak_month['total_sales'] / 1e6:.2f}M) and the weakest is {low_month['Year Month']}
   (${low_month['total_sales'] / 1e6:.2f}M) - a supply chain that is fairly steady
   across the calendar.

## Data quality notes

- Raw DataCo file: 180,519 rows x 53 columns (84.5 MB). This repo ships a
  19-column curated extract of all rows; the exact column mapping is in
  `Dataset/raw/data_dictionary.md`.
- `Benefit_per_order` differs from `Order_Profit_Per_Order` by ~$0.01 in total;
  the model keeps `Order_Profit_Per_Order` as Profit and documents the choice.
- Product descriptions are empty for every row in the source and were dropped.
- Dates were normalised from M/D/Y to ISO 8601 in the extract.
""", encoding="utf-8")
    print(f"wrote {report.relative_to(ROOT)}")
    print(f"\nPipeline complete: {len(paths)} charts, {len(list(proc.iterdir()))} "
          f"processed files, 1 summary")


if __name__ == "__main__":
    main()
