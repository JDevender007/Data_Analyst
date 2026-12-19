"""Statistical testing for A/B experiments (SciPy + statsmodels)."""
import numpy as np
import pandas as pd
from scipy import stats as sps
from statsmodels.stats.proportion import (
    confint_proportions_2indep,
    proportion_effectsize,
    proportions_ztest,
)
from statsmodels.stats.power import NormalIndPower

from .data_loader import CONTROL, TREATMENT


def srm_check(df: pd.DataFrame) -> dict:
    """Sample-ratio-mismatch check: is the split consistent with 50/50?

    H0: equal assignment probability. A significant result (p < 0.05) means the
    randomisation may be flawed and results deserve extra caution.
    """
    counts = df["version"].value_counts()
    n = counts.sum()
    chi2, p = sps.chisquare(counts.values, f_exp=[n / 2, n / 2])
    return {
        "control_n": int(counts[CONTROL]),
        "treatment_n": int(counts[TREATMENT]),
        "imbalance_pct": round(100 * (counts[TREATMENT] - counts[CONTROL]) / n, 2),
        "chi2": round(float(chi2), 3),
        "p_value": round(float(p), 4),
        "srm_detected": bool(p < 0.05),
    }


def two_proportion_test(df: pd.DataFrame, metric: str, alpha: float = 0.05) -> dict:
    """Two-sided two-proportion z-test (treatment vs control) with 95% CI.

    H0: p_treatment = p_control
    H1: p_treatment != p_control
    """
    g = df.groupby("version")[metric].agg(["sum", "count"])
    successes = np.array([g.loc[TREATMENT, "sum"], g.loc[CONTROL, "sum"]])
    nobs = np.array([g.loc[TREATMENT, "count"], g.loc[CONTROL, "count"]])
    z, p = proportions_ztest(successes, nobs, alternative="two-sided")

    p_t = successes[0] / nobs[0]
    p_c = successes[1] / nobs[1]
    lo, hi = confint_proportions_2indep(successes[0], nobs[0], successes[1], nobs[1],
                                       compare="diff", alpha=alpha)
    h = proportion_effectsize(p_t, p_c)
    return {
        "metric": metric,
        "control_rate": round(float(p_c), 4),
        "treatment_rate": round(float(p_t), 4),
        "absolute_diff_pp": round(100 * (p_t - p_c), 2),
        "relative_lift_pct": round(100 * (p_t - p_c) / p_c, 2),
        "ci95_diff_pp": (round(100 * lo, 2), round(100 * hi, 2)),
        "z_stat": round(float(z), 3),
        "p_value": float(f"{p:.4f}"),
        "significant": bool(p < alpha),
        "cohens_h": round(float(h), 4),
    }


def power_analysis(df: pd.DataFrame, metric: str, alpha: float = 0.05, power: float = 0.8) -> dict:
    """Minimum detectable effect at the observed sample size, and achieved power."""
    g = df.groupby("version")[metric].agg(["sum", "count"])
    p_c = g.loc[CONTROL, "sum"] / g.loc[CONTROL, "count"]
    n_per_arm = int(g["count"].min())
    analysis = NormalIndPower()
    mde = analysis.solve_power(effect_size=None, nobs1=n_per_arm, alpha=alpha,
                               power=power, ratio=1.0, alternative="two-sided")
    p_t = g.loc[TREATMENT, "sum"] / g.loc[TREATMENT, "count"]
    observed_h = abs(float(proportion_effectsize(p_t, p_c)))
    achieved = analysis.power(effect_size=observed_h, nobs1=n_per_arm, alpha=alpha, ratio=1.0)
    base_pct = float(p_c)
    # invert Cohen's h to get the detectable absolute change: p2 = sin(asin(sqrt(p1)) + h/2)^2
    p2 = float(np.sin(np.arcsin(np.sqrt(base_pct)) + mde / 2) ** 2)
    mde_pp = round(100 * (p2 - base_pct), 2)
    return {
        "metric": metric,
        "n_per_arm": n_per_arm,
        "baseline_pct": round(100 * base_pct, 2),
        "mde_cohens_h": round(float(mde), 4),
        "mde_pp_approx": abs(mde_pp),
        "achieved_power_for_observed": round(float(achieved), 3),
    }


def gamerounds_summary(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("version")["sum_gamerounds"]
           .agg(["count", "mean", "median", "max"]).round(1).reset_index())
    return out


def rounds_test(df: pd.DataFrame) -> dict:
    """Mann-Whitney U on game rounds (heavy-tailed, so non-parametric)."""
    a = df.loc[df["version"] == TREATMENT, "sum_gamerounds"]
    b = df.loc[df["version"] == CONTROL, "sum_gamerounds"]
    u, p = sps.mannwhitneyu(a, b, alternative="two-sided")
    return {"metric": "sum_gamerounds", "u_stat": round(float(u), 1), "p_value": round(float(p), 4),
            "significant": bool(p < 0.05)}
