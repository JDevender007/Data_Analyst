"""Financial analysis for the Finance Analytics Dashboard.

Every function returns pandas equivalents of the measures defined in the
Power BI semantic model, so the report numbers can be cross-checked against
the raw extract.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def core_kpis(financials: pd.DataFrame) -> dict[str, float]:
    """Headline KPIs mirroring the model's Overview measures.

    Notes
    -----
    ``aggregate_net_margin`` is revenue-weighted (total net income over total
    revenue) while ``median_net_margin`` is the median of the company-level
    ratios. The two differ sharply in this dataset because a handful of
    mega-caps dominate the aggregate.
    """
    revenue = financials["Revenue"]
    net_income = financials["Net Income"]
    equity = financials["Stockholders Equity"]
    debt = financials["Long Term Debt Total"]
    assets = financials["Total Assets"]

    margin_base = financials[revenue.notna() & (revenue != 0)
                             & net_income.notna()]
    roe_base = financials[net_income.notna() & equity.notna()
                          & (equity != 0)]
    dta_base = financials[debt.notna() & assets.notna() & (assets != 0)]

    total_revenue = float(revenue.sum())
    total_net_income = float(net_income.sum())

    return {
        "company_count": int(len(financials)),
        "total_revenue": total_revenue,
        "total_net_income": total_net_income,
        "aggregate_net_margin": total_net_income / total_revenue,
        "median_net_margin": float(
            (margin_base["Net Income"] / margin_base["Revenue"]).median()),
        "median_return_on_equity": float(
            (roe_base["Net Income"] / roe_base["Stockholders Equity"]).median()),
        "median_debt_to_assets": float(
            (dta_base["Long Term Debt Total"] / dta_base["Total Assets"]).median()),
        "free_cash_flow": float(financials["Operating Cash Flow"].sum()
                                - financials["Capex"].sum()),
        "operating_cash_flow_sum": float(financials["Operating Cash Flow"].sum()),
        "capex_sum": float(financials["Capex"].sum()),
        "revenue_reported": int(revenue.notna().sum()),
    }


def sector_summary(financials: pd.DataFrame,
                   sector_dim: pd.DataFrame) -> pd.DataFrame:
    """Per-sector scale, profitability and leverage (mirrors the report charts)."""
    rows = []
    for code, grp in financials.groupby("Sector Code", dropna=False):
        revenue = grp["Revenue"]
        net_income = grp["Net Income"]
        equity = grp["Stockholders Equity"]
        assets = grp["Total Assets"]
        debt = grp["Long Term Debt Total"]

        margin_base = grp[revenue.notna() & (revenue != 0) & net_income.notna()]
        roe_base = grp[net_income.notna() & equity.notna() & (equity != 0)]
        dta_base = grp[debt.notna() & assets.notna() & (assets != 0)]

        margins = margin_base["Net Income"] / margin_base["Revenue"]
        roes = (roe_base["Net Income"] / roe_base["Stockholders Equity"])

        rows.append({
            "Sector Code": code,
            "companies": int(len(grp)),
            "total_revenue": float(revenue.sum()),
            "total_net_income": float(net_income.sum()),
            "aggregate_net_margin": (float(net_income.sum()) / float(revenue.sum())
                                     if revenue.sum() else np.nan),
            "median_net_margin": float(margins.median()) if len(margins) else np.nan,
            "median_return_on_equity": float(roes.median()) if len(roes) else np.nan,
            "median_debt_to_assets": (float((dta_base["Long Term Debt Total"]
                                             / dta_base["Total Assets"]).median())
                                      if len(dta_base) else np.nan),
            "negative_margin_share": (float((margins < 0).mean())
                                      if len(margins) else np.nan),
        })

    out = pd.DataFrame(rows)
    out = out.merge(sector_dim[["Sector Code", "Sector Name"]],
                    on="Sector Code", how="left")
    return (out.sort_values("total_revenue", ascending=False)
            .reset_index(drop=True))


def top_companies(financials: pd.DataFrame, companies: pd.DataFrame,
                  n: int = 15) -> pd.DataFrame:
    """Largest companies by reported revenue, with their derived ratios."""
    df = financials.merge(
        companies[["Company Key", "Company Name", "Ticker"]],
        on="Company Key", how="left")
    top = (df.dropna(subset=["Revenue"])
           .sort_values("Revenue", ascending=False)
           .head(n)
           .loc[:, ["Company Key", "Company Name", "Ticker", "Sector Code",
                    "Revenue", "Net Income", "Net Margin", "Return on Equity"]]
           .reset_index(drop=True))
    return top


def liquidity_profile(financials: pd.DataFrame) -> pd.DataFrame:
    """Cash, debt and equity structure for the companies that report all three."""
    base = financials[financials["Cash and Equivalents"].notna()
                      & financials["Long Term Debt Total"].notna()
                      & financials["Stockholders Equity"].notna()].copy()
    if base.empty:
        return pd.DataFrame(columns=["Company Key", "Company Name",
                                     "Cash and Equivalents",
                                     "Long Term Debt Total",
                                     "Stockholders Equity", "net_debt"])
    base["net_debt"] = (base["Long Term Debt Total"]
                        - base["Cash and Equivalents"])
    return (base[["Company Key", "Cash and Equivalents",
                  "Long Term Debt Total", "Stockholders Equity", "net_debt"]]
            .sort_values("net_debt", ascending=False)
            .reset_index(drop=True))


def negative_margin_companies(financials: pd.DataFrame,
                              companies: pd.DataFrame,
                              n: int = 10) -> pd.DataFrame:
    """Companies with reported revenue and the deepest net losses."""
    df = financials.merge(companies[["Company Key", "Company Name"]],
                          on="Company Key", how="left")
    base = df[df["Revenue"].notna() & (df["Revenue"] != 0)
              & df["Net Income"].notna()].copy()
    base["net_loss"] = -base["Net Income"]
    return (base.sort_values("Net Income")
            .head(n)
            .loc[:, ["Company Key", "Company Name", "Sector Code",
                     "Revenue", "Net Income", "Net Margin"]]
            .reset_index(drop=True))
