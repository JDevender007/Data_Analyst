"""Statistical tests for campaign factors (SciPy)."""
import numpy as np
import pandas as pd
from scipy import stats


def chi_square(df: pd.DataFrame, column: str, target: str = "subscribed") -> dict:
    """Chi-square independence test with Cramer's V effect size.

    H0: subscription is independent of `column`.
    Cramer's V: 0 = no association, 1 = perfect (0.1 small, 0.3 medium, 0.5 large).
    """
    table = pd.crosstab(df[column], df[target])
    chi2, p, dof, expected = stats.chi2_contingency(table)
    n = table.values.sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    min_expected = expected.min()
    return {
        "factor": column,
        "chi2": round(float(chi2), 1),
        "dof": int(dof),
        "p_value": float(p),
        "significant": p < 0.05,
        "cramers_v": round(float(v), 3),
        "min_expected_count": round(float(min_expected), 1),
        "assumption_ok": bool(min_expected >= 5),
    }


def duration_test(df: pd.DataFrame) -> dict:
    """Welch t-test on call duration between converted and non-converted.

    Descriptive only: call duration is known after the call, so it cannot be
    used to decide who to call (UCI documentation).
    """
    a = df.loc[df["subscribed"] == 1, "duration_min"]
    b = df.loc[df["subscribed"] == 0, "duration_min"]
    t, p = stats.ttest_ind(a, b, equal_var=False)
    diff = a.mean() - b.mean()
    pooled = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return {
        "mean_subscribed": round(float(a.mean()), 2),
        "mean_not": round(float(b.mean()), 2),
        "difference_minutes": round(float(diff), 2),
        "t_stat": round(float(t), 2),
        "p_value": float(f"{p:.3g}"),
        "cohens_d": round(float(diff / pooled), 2),
    }


def test_all(df: pd.DataFrame, factors: list[str]) -> pd.DataFrame:
    return pd.DataFrame([chi_square(df, f) for f in factors]).sort_values("cramers_v", ascending=False)
