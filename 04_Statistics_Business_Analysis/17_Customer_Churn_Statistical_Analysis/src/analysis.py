"""Descriptive churn analysis."""
import pandas as pd


def key_metrics(df: pd.DataFrame) -> dict:
    return {
        "customers": int(len(df)),
        "churned": int(df["Churn"].sum()),
        "churn_rate_pct": round(100 * df["Churn"].mean(), 2),
        "avg_tenure_months": round(float(df["tenure"].mean()), 1),
        "avg_monthly_charges": round(float(df["MonthlyCharges"].mean()), 2),
        "avg_total_charges": round(float(df["TotalCharges"].mean()), 2),
        "monthly_revenue_at_risk": round(float(df.loc[df["Churn"] == 1, "MonthlyCharges"].sum()), 2),
    }


def churn_by(df: pd.DataFrame, column: str, min_rows: int = 50) -> pd.DataFrame:
    out = (df.groupby(column, observed=True)
           .agg(customers=("customerID", "count"), churned=("Churn", "sum"))
           .reset_index())
    out["churn_rate_pct"] = (100 * out["churned"] / out["customers"]).round(2)
    out = out[out["customers"] >= min_rows]
    return out.sort_values("churn_rate_pct", ascending=False).reset_index(drop=True)


def tenure_profile(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("tenure_band", observed=True)
           .agg(customers=("customerID", "count"), churned=("Churn", "sum"),
                avg_monthly=("MonthlyCharges", "mean"))
           .reset_index())
    out["churn_rate_pct"] = (100 * out["churned"] / out["customers"]).round(2)
    out["avg_monthly"] = out["avg_monthly"].round(2)
    return out


def numeric_summary(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("Churn")[["tenure", "MonthlyCharges", "TotalCharges"]]
           .agg(["mean", "median"]).round(2))
    out.index = out.index.map({0: "stayed", 1: "churned"})
    return out


def correlations_with_churn(df: pd.DataFrame) -> pd.Series:
    """Point-biserial correlations (Pearson on 0/1 target) for numeric columns."""
    numeric = df[["Churn", "tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]]
    corr = numeric.corr()["Churn"].drop("Churn").round(3)
    return corr.sort_values(key=abs, ascending=False)
