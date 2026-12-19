"""Charts for the A/B test analysis (Matplotlib / Seaborn)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

NAVY = "#1F3864"
ACCENT = "#2F5597"
GREEN = "#548235"
RED = "#C00000"

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def group_sizes(sizes: pd.Series) -> Path:
    fig, ax = plt.subplots(figsize=(6, 3.2))
    sns.barplot(x=sizes.index, y=sizes.values, hue=sizes.index, palette=[ACCENT, NAVY], legend=False, ax=ax)
    ax.set_title("Players per group (random split check)")
    ax.set_ylabel("Players")
    ax.bar_label(ax.containers[0], fmt="%.0f", fontsize=9)
    return _save(fig, "01_group_sizes.png")


def retention_with_ci(df: pd.DataFrame) -> Path:
    from scipy.stats import norm
    rows = []
    for metric, label in (("retention_1", "1-day"), ("retention_7", "7-day")):
        for group, sub in df.groupby("version"):
            n = len(sub)
            p = sub[metric].mean()
            se = np.sqrt(p * (1 - p) / n)
            rows.append({"metric": label, "group": group, "rate": 100 * p,
                         "err": 100 * 1.96 * se})
    data = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=data, x="metric", y="rate", hue="group", ax=ax,
                palette={"gate_30": ACCENT, "gate_40": NAVY}, errorbar=None)
    for i, (_, row) in enumerate(data.iterrows()):
        x = (i % 2) * 1.0 + (i // 2 - 0.5) * 0.2
        ax.errorbar(x, row["rate"], yerr=row["err"], color="black", capsize=4, linewidth=1)
    ax.set_title("Retention by group (95% CI)")
    ax.set_xlabel("")
    ax.set_ylabel("Retention %")
    ax.legend(title="")
    return _save(fig, "02_retention_ci.png")


def rounds_distribution(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.6))
    sns.histplot(np.log1p(df.loc[df.version == "gate_30", "sum_gamerounds"]), bins=60,
                 color=ACCENT, alpha=0.55, label="gate_30", ax=ax, stat="density")
    sns.histplot(np.log1p(df.loc[df.version == "gate_40", "sum_gamerounds"]), bins=60,
                 color=NAVY, alpha=0.45, label="gate_40", ax=ax, stat="density")
    ax.set_title("Game rounds distribution (log scale)")
    ax.set_xlabel("log(1 + rounds)")
    ax.legend()
    return _save(fig, "03_rounds_distribution.png")


def retention_by_rounds(table: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    sns.barplot(data=table, x="rounds_band", y="retention_7_pct", hue="version",
                palette={"gate_30": ACCENT, "gate_40": NAVY}, ax=ax)
    ax.set_title("7-day retention by engagement band")
    ax.set_xlabel("Game rounds played")
    ax.set_ylabel("Retention 7-day %")
    ax.legend(title="")
    return _save(fig, "04_retention_by_rounds.png")


def diff_ci(ci: tuple, point: float, p: float) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ax.axvline(0, color="black", linewidth=1)
    ax.errorbar(point, 0, xerr=[[point - ci[0]], [ci[1] - point]], fmt="o", color=NAVY, capsize=5, markersize=7)
    ax.set_yticks([])
    ax.set_xlabel("Difference in 7-day retention (percentage points)")
    ax.set_title(f"Treatment - Control = {point:.2f} pp   (95% CI {ci[0]:.2f} … {ci[1]:.2f}, p = {p:.4f})")
    ax.set_ylim(-0.5, 0.5)
    return _save(fig, "05_difference_ci.png")


def power_curve(baseline: float, n_per_arm: int) -> Path:
    from statsmodels.stats.power import NormalIndPower
    from statsmodels.stats.proportion import proportion_effectsize
    analysis = NormalIndPower()
    deltas_pp = np.arange(0.2, 3.01, 0.2)
    powers = []
    for d in deltas_pp:
        alt = min(baseline + d / 100, 0.999)
        h = abs(proportion_effectsize(alt, baseline))
        powers.append(analysis.power(effect_size=h, nobs1=n_per_arm, alpha=0.05, ratio=1.0))
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.plot(deltas_pp, powers, color=NAVY, marker="o", markersize=3)
    ax.axhline(0.8, color=RED, linestyle="--", linewidth=1, label="80% power")
    ax.set_title(f"Power curve (baseline {100 * baseline:.1f}%, n = {n_per_arm:,}/group)")
    ax.set_xlabel("True effect (percentage points)")
    ax.set_ylabel("Power")
    ax.legend()
    return _save(fig, "06_power_curve.png")


def make_all(df, sizes, rounds_table, ci_point, power_baseline, n_per_arm) -> list[Path]:
    diff_ci_tuple, point, p = ci_point
    return [
        group_sizes(sizes),
        retention_with_ci(df),
        rounds_distribution(df),
        retention_by_rounds(rounds_table),
        diff_ci(diff_ci_tuple, point, p),
        power_curve(power_baseline, n_per_arm),
    ]
