"""End-to-end pipeline for Project 25: star schema -> measures -> charts -> summary.

Run from the project root:  python run_analysis.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src import analysis, visualization
from src.data_loader import build_model, summarise_dimensions

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def section(title: str) -> None:
    print(f"\n{'=' * 74}\n{title}\n{'=' * 74}")


def main() -> None:
    model = build_model()
    sessions = model["Session"]
    months = model["Month"]
    visitors = model["VisitorType"]
    traffic = model["TrafficType"]

    section("1. Star schema")
    dims = summarise_dimensions(sessions, months, visitors, traffic)
    for k, v in dims.items():
        print(f"{k:24s} {v:,}")

    section("2. Measures (DAX equivalents)")
    kpis = analysis.core_kpis(sessions)
    for k, v in kpis.items():
        print(f"{k:24s} {v:,.6f}" if isinstance(v, float) else f"{k:24s} {v:,}")

    section("3. Cuts")
    month_df = analysis.month_summary(sessions, months)
    visitor_df = analysis.visitor_summary(sessions, visitors)
    traffic_df = analysis.traffic_summary(sessions, traffic)
    bands_df = analysis.page_value_bands(sessions)
    exit_df = analysis.exit_rate_summary(sessions)
    depth_df = analysis.depth_summary(sessions)
    weekend_df = analysis.weekend_summary(sessions)
    conc = analysis.page_value_concentration(sessions)

    print("-- month --")
    print(month_df[["Month Key", "sessions", "conversions", "conversion_rate"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- visitor type --")
    print(visitor_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- top 10 traffic sources --")
    print(traffic_df.head(10).to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- page value bands --")
    print(bands_df[["Page Value Band", "sessions", "conversions", "conversion_rate",
                    "session_share", "conversion_share"]]
          .to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- exit-rate quintiles --")
    print(exit_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- page-depth quintiles --")
    print(depth_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("\n-- weekend --")
    print(weekend_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\nvaluable sessions: {conc['valuable_session_share']:.2%} of sessions, "
          f"{conc['valuable_conversion_share']:.2%} of conversions")

    section("4. Processed data")
    proc = OUT / "processed_data"
    proc.mkdir(parents=True, exist_ok=True)
    (proc / "kpis.json").write_text(json.dumps(kpis, indent=2) + "\n", encoding="utf-8")
    month_df.to_csv(proc / "month_summary.csv", index=False)
    visitor_df.to_csv(proc / "visitor_summary.csv", index=False)
    traffic_df.to_csv(proc / "traffic_summary.csv", index=False)
    bands_df.to_csv(proc / "page_value_bands.csv", index=False)
    for f in sorted(proc.iterdir()):
        print(f"wrote {f.name}")

    section("5. Charts")
    paths = visualization.build_all_charts(sessions, months, visitors, traffic,
                                           OUT / "charts")

    section("6. Summary report")
    best_month = month_df.loc[month_df["conversion_rate"].idxmax()]
    worst_month = month_df.loc[month_df["conversion_rate"].idxmin()]
    new_v = visitor_df.set_index("Visitor Type Key").loc["New_Visitor"]
    ret_v = visitor_df.set_index("Visitor Type Key").loc["Returning_Visitor"]
    best_traffic = traffic_df.loc[traffic_df["conversion_rate"].idxmax()]
    exit_low = exit_df.iloc[0]
    exit_high = exit_df.iloc[-1]
    top_band = bands_df.iloc[-1]

    report = OUT / "reports" / "analysis_summary.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"""# Marketing Analytics Summary

UCI Online Shoppers Purchasing Intention extract · {dims['sessions']:,} sessions ·
{dims['months_observed']} observed months · {dims['traffic_types_observed']} traffic sources.

## Headline measures

| Measure | Value |
|---|---:|
| Sessions | {kpis['sessions']:,} |
| Conversions | {kpis['conversions']:,} |
| Conversion rate | {kpis['conversion_rate']:.2%} |
| Avg page value | {kpis['avg_page_value']:.3f} |
| Avg bounce rate | {kpis['avg_bounce_rate']:.2%} |
| Avg exit rate | {kpis['avg_exit_rate']:.2%} |
| Avg session minutes | {kpis['avg_session_minutes']:.1f} |
| Pages per session | {kpis['pages_per_session']:.1f} |

## Findings

1. **Page value is the strongest purchase signal.** Sessions with Page Values = 0
   convert at {bands_df.iloc[0]['conversion_rate']:.1%}; the 100+ band converts at
   {top_band['conversion_rate']:.1%}. Only {conc['valuable_session_share']:.1%} of sessions have any
   page value, yet they carry {conc['valuable_conversion_share']:.1%} of all conversions.
2. **Seasonality dominates the month cut.** {best_month['Month Key']} converts at
   {best_month['conversion_rate']:.1%} ({best_month['conversions']:,} of {best_month['sessions']:,} sessions) while
   {worst_month['Month Key']} converts at {worst_month['conversion_rate']:.1%}. The two months differ by
   {best_month['conversion_rate'] / worst_month['conversion_rate']:.0f}x.
3. **New visitors convert at nearly twice the returning rate.**
   New: {new_v['conversion_rate']:.1%} ({new_v['conversions']:,}/{new_v['sessions']:,}) vs returning:
   {ret_v['conversion_rate']:.1%} ({ret_v['conversions']:,}/{ret_v['sessions']:,}). Returning traffic is
   {ret_v['sessions'] / dims['sessions']:.0%} of all sessions - the site depends on a visitor pool that
   buys rarely.
4. **Exit rate is monotone against conversion.** The lowest exit-rate quintile converts at
   {exit_low['conversion_rate']:.1%}; the highest at {exit_high['conversion_rate']:.1%}.
5. **Traffic sources differ in quality, not just volume.** The busiest source
   ({traffic_df.iloc[0]['Traffic Source']}: {traffic_df.iloc[0]['sessions']:,} sessions) converts at
   {traffic_df.iloc[0]['conversion_rate']:.1%}; the best source by rate
   ({best_traffic['Traffic Source']}, {best_traffic['sessions']:,} sessions) converts at
   {best_traffic['conversion_rate']:.1%}.

## Data quality notes

- 125 exact-duplicate rows are kept: sessions can genuinely share identical
  feature vectors, and UCI documents no de-duplication rule.
- Only 10 of 12 months appear in the extract (no January or April); the Month
  dimension still contains all 12 so the model stays calendar-complete.
- Operating system, browser, region and traffic codes are anonymised by UCI -
  the model labels them generically rather than inventing channel names.
""", encoding="utf-8")
    print(f"wrote {report.relative_to(ROOT)}")
    print(f"\nPipeline complete: {len(paths)} charts, {len(list(proc.iterdir()))} "
          f"processed files, 1 summary")


if __name__ == "__main__":
    main()
