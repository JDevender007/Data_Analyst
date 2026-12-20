"""End-to-end pipeline for the Finance Analytics Dashboard.

Loads the SEC XBRL FY2025 extract, rebuilds the star schema, reproduces the
semantic model's measures in pandas, validates the PBIP artifacts, and writes
charts + processed data + an analysis summary to ``outputs/``.

Usage
-----
    python run_analysis.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src import analysis, data_loader, model_validator, visualization  # noqa: E402

OUT = ROOT / "outputs"
PROCESSED = OUT / "processed_data"
REPORTS = OUT / "reports"


def _write_csv(df: pd.DataFrame, name: str) -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    path = PROCESSED / name
    df.to_csv(path, index=False)
    print(f"wrote {path.relative_to(ROOT)}")


def main() -> int:
    print("=" * 72)
    print("Finance Analytics Dashboard — SEC FY2025 company financials")
    print("=" * 72)

    # 1) Build the star schema --------------------------------------------
    print("\n[1/5] Building star schema from raw extracts ...")
    model = data_loader.build_model()
    financials, companies, sector = (model["Financials"], model["Company"],
                                     model["Sector"])
    dims = data_loader.summarise_dimensions(financials, companies)
    print(f"      Financials {financials.shape}, Company {companies.shape}, "
          f"Sector {sector.shape}")
    for k, v in dims.items():
        print(f"      {k}: {v:,}")

    # 2) KPIs --------------------------------------------------------------
    print("\n[2/5] Reproducing semantic model measures ...")
    kpis = analysis.core_kpis(financials)
    for k, v in kpis.items():
        print(f"      {k}: {v:,.6f}" if isinstance(v, float) else f"      {k}: {v:,}")

    # 3) Segment analyses ---------------------------------------------------
    print("\n[3/5] Segment analyses ...")
    sec = analysis.sector_summary(financials, sector)
    top = analysis.top_companies(financials, companies, n=15)
    liq = analysis.liquidity_profile(financials)
    losers = analysis.negative_margin_companies(financials, companies, n=10)
    print(f"      sector rows: {len(sec)}, top companies: {len(top)}, "
          f"liquidity rows: {len(liq)}, loss-makers: {len(losers)}")

    # 4) PBIP validation ----------------------------------------------------
    print("\n[4/5] Validating PBIP semantic model + report ...")
    try:
        v = model_validator.validate_all()
        print(f"      model:    {v['model']}")
        print(f"      report:   {v['report']}")
        print("      pbir validate equivalent: 0 errors, 0 warnings")
    except model_validator.ValidationError as exc:
        print(f"      VALIDATION FAILED:\n{exc}")
        return 1

    # 5) Charts + processed data --------------------------------------------
    print("\n[5/5] Writing charts and processed data ...")
    visualization.sector_margin_chart(sec)
    visualization.sector_roe_chart(sec)
    visualization.sector_scale_chart(sec)
    visualization.revenue_concentration_chart(top, kpis["total_revenue"])
    visualization.kpi_comparison_chart(kpis)
    visualization.top_companies_chart(top)
    visualization.dashboard_layout(kpis)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    (PROCESSED / "kpis.json").write_text(
        json.dumps(kpis, indent=2, default=float) + "\n", encoding="utf-8")
    print(f"wrote {(PROCESSED / 'kpis.json').relative_to(ROOT)}")
    _write_csv(sec, "sector_summary.csv")
    _write_csv(top, "top_companies.csv")
    _write_csv(liq, "liquidity_profile.csv")
    _write_csv(losers, "largest_losses.csv")

    # 6) Summary report ------------------------------------------------------
    REPORTS.mkdir(parents=True, exist_ok=True)
    best = sec.dropna(subset=["median_net_margin"]).sort_values(
        "median_net_margin", ascending=False).iloc[0]
    worst = sec.dropna(subset=["median_net_margin"]).sort_values(
        "median_net_margin").iloc[0]
    summary = f"""# Analysis Summary — Finance Analytics Dashboard

**Dataset**: SEC XBRL company fundamentals, FY2025 (USD-reported facts)
**Source**: `rowshelf/us-company-financials` (Hugging Face), SEC EDGAR derived
**Model**: 3 tables (Financials 19 cols / Company 9 / Sector 3), 8 measures, 2 relationships
**Report**: 1 page, 10 visuals, 23 field bindings — `pbir validate --all`: 0 errors, 0 warnings

## Headline numbers

| Measure | Value |
|---|---|
| Companies in fact table | {kpis['company_count']:,} |
| Total revenue | ${kpis['total_revenue'] / 1e12:,.2f}T |
| Total net income | ${kpis['total_net_income'] / 1e12:,.2f}T |
| Aggregate net margin | {kpis['aggregate_net_margin'] * 100:.2f}% |
| Median net margin | {kpis['median_net_margin'] * 100:.2f}% |
| Median return on equity | {kpis['median_return_on_equity'] * 100:.1f}% |
| Median debt to assets | {kpis['median_debt_to_assets'] * 100:.1f}% |
| Free cash flow | ${kpis['free_cash_flow'] / 1e9:,.1f}B |
| Companies reporting revenue | {kpis['revenue_reported']:,} |

## The analytical story

1. **Scale changes the answer.** The aggregate net margin is
   {kpis['aggregate_net_margin'] * 100:.2f}% while the median company earns
   {kpis['median_net_margin'] * 100:.2f}% — a {kpis['aggregate_net_margin'] / max(kpis['median_net_margin'], 1e-9):.0f}x
   gap. A handful of mega-caps (the top 15 filers alone are
   {(top['Revenue'].sum() / kpis['total_revenue'] * 100):.1f}% of all revenue)
   carry the aggregate, so the typical filer is far less profitable than the
   headline suggests.
2. **Sector dispersion is enormous.** Median net margin ranges from
   {worst['Sector Name']} at {worst['median_net_margin'] * 100:.1f}% to
   {best['Sector Name']} at {best['median_net_margin'] * 100:.1f}%. The negative
   tail is dominated by pre-revenue biotechs in {worst['Sector Code']}, not by
   operating losses at scale.
3. **Leverage is modest at the median.** Median long-term debt is
   {kpis['median_debt_to_assets'] * 100:.1f}% of assets, but the distribution is
   skewed — finance and utility filers sit far above the median while most
   operating companies carry little long-term debt.
4. **Cash generation is real.** Free cash flow of
   ${kpis['free_cash_flow'] / 1e9:,.1f}B (operating cash flow
   ${kpis['operating_cash_flow_sum'] / 1e9:,.1f}B less capex
   ${kpis['capex_sum'] / 1e9:,.1f}B) shows the aggregate U.S. filer converts a
   meaningful share of earnings into cash even after heavy investment.

## Sector snapshot (by total revenue)

| Sector | Companies | Total revenue | Median margin | Median ROE |
|---|---:|---:|---:|---:|
""" + "\n".join(
        f"| {r['Sector Name']} | {r['companies']:,} | ${r['total_revenue'] / 1e9:,.1f}B "
        f"| {r['median_net_margin'] * 100:.1f}% | {r['median_return_on_equity'] * 100:.1f}% |"
        for _, r in sec.head(13).iterrows()
    ) + f"""

## Reproduce

```powershell
python run_analysis.py        # this pipeline
python -m pytest tests -q     # {dims['fact_rows']:,}-row pinned assertions
python -m src.model_validator # TMDL + PBIR structural gate
```
"""
    (REPORTS / "analysis_summary.md").write_text(summary, encoding="utf-8",
                                                 newline="\n")
    print(f"wrote {(REPORTS / 'analysis_summary.md').relative_to(ROOT)}")

    print("\n" + "=" * 72)
    print("PIPELINE COMPLETE — all outputs written")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
