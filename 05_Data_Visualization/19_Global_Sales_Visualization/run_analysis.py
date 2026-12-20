"""Global Sales Visualization - end-to-end run.

Run from the project root:
    python run_analysis.py
"""
from src import analysis, visualization
from src.data_loader import load_orders, PROJECT_ROOT

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    df = load_orders()
    analysis.validate_period(df)

    market = analysis.by_market(df)
    top = analysis.top_countries(df, 15)
    monthly = analysis.monthly_trend(df)
    yearly = analysis.yearly_growth(monthly)
    matrix = analysis.category_matrix(df)
    segment = analysis.segment_split(df)
    ship = analysis.ship_mode_stats(df)
    dm = analysis.discount_vs_margin(df)
    countries = analysis.country_summary(df)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    market.to_csv(PROCESSED / "by_market.csv", index=False)
    top.to_csv(PROCESSED / "top_countries.csv", index=False)
    yearly.to_csv(PROCESSED / "yearly_growth.csv", index=False)
    countries.to_csv(PROCESSED / "by_country.csv", index=False)

    charts = visualization.make_all(df, market, top, monthly, yearly,
                                    matrix, segment, ship, dm, countries)

    best = market.iloc[0]
    worst = market.iloc[-1]
    lines = [
        "# Global Sales Visualization - summary", "",
        f"- orders: {len(df):,} | countries: {df['Country'].nunique()} | markets: {df['Market'].nunique()}",
        f"- period: {df['Order Date'].min().date()} -> {df['Order Date'].max().date()}",
        f"- total sales: ${df['Sales'].sum():,.0f} | total profit: ${df['Profit'].sum():,.0f}"
        f" ({df['Profit'].sum()/df['Sales'].sum()*100:.1f}% margin)", "",
        "## Markets", "",
        "| Market | Sales | Profit | Margin % | Orders |", "|---|---:|---:|---:|---:|",
    ]
    lines += [f"| {r.Market} | ${r.sales:,.0f} | ${r.profit:,.0f} | {r.margin_pct} | {r.orders:,} |"
              for r in market.itertuples()]
    lines += ["", f"- strongest market: **{best['Market']}** (${best['sales']:,.0f})",
              f"- weakest market: **{worst['Market']}** (${worst['sales']:,.0f}, "
              f"margin {worst['margin_pct']}%)", "",
              "## Yearly growth", "",
              "| Year | Sales | YoY % |", "|---|---:|---:|"]
    lines += [f"| {int(r.year)} | ${r.sales:,.0f} | "
              + ("-" if pd_isna(r.yoy_pct) else f"{r.yoy_pct:+.1f}%") + " |"
              for r in yearly.itertuples()]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nreport: {REPORT}")


def pd_isna(v) -> bool:
    return v != v


if __name__ == "__main__":
    main()
