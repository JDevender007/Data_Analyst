"""Attrition and workforce analysis for the HR Analytics Dashboard.

Every function returns pandas equivalents of the measures defined in the
Power BI semantic model, so the report numbers can be cross-checked against
the raw extract.
"""

from __future__ import annotations

import pandas as pd


def core_kpis(df: pd.DataFrame) -> dict[str, float]:
    """Headline KPIs mirroring the model's measures."""
    headcount = len(df)
    leavers = int(df["left"].sum())
    return {
        "headcount": headcount,
        "attrition_count": leavers,
        "attrition_rate": leavers / headcount,
        "avg_monthly_income": float(df["MonthlyIncome"].mean()),
        "avg_age": float(df["Age"].mean()),
        "avg_tenure": float(df["YearsAtCompany"].mean()),
        "overtime_share": float((df["OverTime"] == "Yes").mean()),
        "avg_job_satisfaction": float(df["JobSatisfaction"].mean()),
    }


def attrition_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Headcount, leavers and attrition rate grouped by ``column``."""
    grouped = (
        df.groupby(column, observed=True)
        .agg(headcount=("EmployeeNumber", "count"),
             attrition_count=("left", "sum"),
             avg_monthly_income=("MonthlyIncome", "mean"))
        .reset_index()
        .rename(columns={column: column})
    )
    grouped["attrition_rate"] = grouped["attrition_count"] / grouped["headcount"]
    grouped["avg_monthly_income"] = grouped["avg_monthly_income"].round(2)
    return grouped.sort_values("attrition_rate", ascending=False).reset_index(drop=True)


def leaver_profile(df: pd.DataFrame) -> pd.DataFrame:
    """Leavers vs stayers on the dimensions that separate them."""
    profile = (
        df.groupby("Attrition")
        .agg(headcount=("EmployeeNumber", "count"),
             avg_monthly_income=("MonthlyIncome", "mean"),
             avg_tenure=("YearsAtCompany", "mean"),
             avg_age=("Age", "mean"),
             avg_job_satisfaction=("JobSatisfaction", "mean"),
             overtime_share=("OverTime", lambda s: (s == "Yes").mean()))
        .round(3)
        .reset_index()
    )
    return profile


def overtime_impact(df: pd.DataFrame) -> pd.DataFrame:
    """Attrition split by overtime status - the strongest single signal."""
    impact = (
        df.groupby("OverTime")
        .agg(headcount=("EmployeeNumber", "count"),
             attrition_count=("left", "sum"),
             avg_monthly_income=("MonthlyIncome", "mean"))
        .reset_index()
    )
    impact["attrition_rate"] = impact["attrition_count"] / impact["headcount"]
    impact["avg_monthly_income"] = impact["avg_monthly_income"].round(2)
    return impact.sort_values("attrition_rate", ascending=False).reset_index(drop=True)
