"""End-to-end financial data analysis (AAPL + TSLA daily prices).

Run from the project root:
    python run_analysis.py
"""
from pathlib import Path

from src.data_loader import load_all, PROJECT_ROOT
from src import analysis, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    stocks = load_all()
    aapl, tsla = stocks["AAPL"], stocks["TSLA"]

    sums = [analysis.summary(aapl), analysis.summary(tsla)]
    corr, merged = analysis.correlation(aapl, tsla)
    anom_a = analysis.detect_anomalies(aapl)
    anom_t = analysis.detect_anomalies(tsla)
    periods_a = analysis.period_comparison(aapl)
    monthly_a = analysis.monthly_returns(aapl)

    charts = [
        visualization.price_with_ma(aapl, "AAPL", "01_aapl_price_ma.png"),
        visualization.price_with_ma(tsla, "TSLA", "02_tsla_price_ma.png"),
        visualization.drawdown(aapl, "AAPL", "03_aapl_drawdown.png"),
        visualization.drawdown(tsla, "TSLA", "04_tsla_drawdown.png"),
        visualization.return_distribution(aapl, tsla),
        visualization.anomalies(aapl, anom_a, "AAPL", "06_aapl_anomalies.png"),
        visualization.monthly_bars(monthly_a, "AAPL", "07_aapl_monthly_returns.png"),
        visualization.correlation_scatter(merged, corr["pearson_r"]),
        visualization.rolling_vol(analysis.rolling_volatility(aapl), analysis.rolling_volatility(tsla)),
    ]

    PROCESSED.mkdir(parents=True, exist_ok=True)
    for t, df in stocks.items():
        df.to_csv(PROCESSED / f"{t.lower()}_processed.csv", index=False)
    anom_a.to_csv(PROCESSED / "aapl_anomalies.csv", index=False)
    anom_t.to_csv(PROCESSED / "tsla_anomalies.csv", index=False)

    lines = ["# Financial Data Analysis - summary", "", "## Risk / return profile", "",
             "| Metric | AAPL | TSLA |", "|---|---:|---:|"]
    keys = [k for k in sums[0] if k != "ticker"]
    lines += [f"| {k} | {sums[0][k]} | {sums[1][k]} |" for k in keys]
    lines += ["", "## Correlation (overlap period)", ""]
    lines += [f"- {k}: {v}" for k, v in corr.items()]
    lines += ["", "## AAPL period comparison", "",
              "| Period | From | To | Avg daily return % | Volatility % |", "|---|---|---|---:|---:|"]
    lines += [f"| {r.period} | {r.start} | {r.end} | {r.avg_daily_return_pct} | {r.volatility_pct} |"
              for r in periods_a.itertuples()]
    lines += ["", "## Anomalies (|z| > 3)", "",
              f"- AAPL: {len(anom_a)} days", f"- TSLA: {len(anom_t)} days"]
    lines += ["", "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:26]))
    print(f"\ncharts: {len(charts)}")
    print(f"report: {REPORT}")


if __name__ == "__main__":
    main()
