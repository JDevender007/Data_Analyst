"""Hypothesis tests for churn drivers (SciPy + statsmodels)."""
import numpy as np
import pandas as pd
from scipy import stats as sps
import statsmodels.api as sm


def chi_square(df: pd.DataFrame, column: str, target: str = "Churn") -> dict:
    """Chi-square independence test with Cramer's V.

    H0: churn is independent of `column`.
    """
    table = pd.crosstab(df[column], df[target])
    chi2, p, dof, expected = sps.chi2_contingency(table)
    n = table.values.sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    return {
        "factor": column,
        "chi2": round(float(chi2), 1),
        "dof": int(dof),
        "p_value": float(f"{p:.3g}"),
        "significant": bool(p < 0.05),
        "cramers_v": round(float(v), 3),
        "min_expected": round(float(expected.min()), 1),
        "assumption_ok": bool(expected.min() >= 5),
    }


def test_all(df: pd.DataFrame, factors: list[str]) -> pd.DataFrame:
    return (pd.DataFrame([chi_square(df, f) for f in factors])
            .sort_values("cramers_v", ascending=False).reset_index(drop=True))


def charges_test(df: pd.DataFrame) -> dict:
    """Welch t-test: monthly charges of churned vs retained customers."""
    a = df.loc[df["Churn"] == 1, "MonthlyCharges"]
    b = df.loc[df["Churn"] == 0, "MonthlyCharges"]
    t, p = sps.ttest_ind(a, b, equal_var=False)
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return {
        "mean_churned": round(float(a.mean()), 2),
        "mean_stayed": round(float(b.mean()), 2),
        "difference": round(float(a.mean() - b.mean()), 2),
        "t_stat": round(float(t), 2),
        "p_value": float(f"{p:.3g}"),
        "cohens_d": round(float((a.mean() - b.mean()) / pooled), 2),
    }


def tenure_test(df: pd.DataFrame) -> dict:
    """Mann-Whitney U: tenure of churned vs retained (right-skewed)."""
    a = df.loc[df["Churn"] == 1, "tenure"]
    b = df.loc[df["Churn"] == 0, "tenure"]
    u, p = sps.mannwhitneyu(a, b, alternative="two-sided")
    return {"median_churned": float(a.median()), "median_stayed": float(b.median()),
            "u_stat": round(float(u), 1), "p_value": float(f"{p:.3g}")}


def logistic_model(df: pd.DataFrame) -> pd.DataFrame:
    """Logistic regression churn ~ tenure + monthly charges + contract.

    Reported for association, not causation. OR = exp(coefficient).
    """
    d = df.copy()
    d["is_month_to_month"] = (d["Contract"] == "Month-to-month").astype(int)
    d["is_one_year"] = (d["Contract"] == "One year").astype(int)
    X = sm.add_constant(d[["tenure", "MonthlyCharges", "is_month_to_month", "is_one_year"]])
    model = sm.Logit(d["Churn"], X).fit(disp=0)
    out = pd.DataFrame({
        "coef": model.params.round(3),
        "odds_ratio": np.exp(model.params).round(3),
        "p_value": model.pvalues.map(lambda p: float(f"{p:.3g}")),
        "ci_low_or": np.exp(model.conf_int()[0]).round(3),
        "ci_high_or": np.exp(model.conf_int()[1]).round(3),
    })
    out.attrs["pseudo_r2"] = round(float(model.prsquared), 3)
    return out
