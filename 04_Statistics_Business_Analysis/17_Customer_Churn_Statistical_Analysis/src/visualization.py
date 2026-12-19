"""Charts for the churn analysis (Matplotlib / Seaborn)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

NAVY = "#1F3864"
ACCENT = "#2F5597"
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


def churn_by_contract(table: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    sns.barplot(data=table, x="Contract", y="churn_rate_pct", color=ACCENT, ax=ax)
    ax.set_title("Churn rate by contract type")
    ax.set_xlabel("")
    ax.set_ylabel("Churn %")
    ax.bar_label(ax.containers[0], fmt="%.1f%%", fontsize=9)
    return _save(fig, "01_churn_by_contract.png")


def tenure_distribution(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    sns.histplot(data=df, x="tenure", hue="Churn", bins=30, stat="density",
                 common_norm=False, palette={0: ACCENT, 1: RED}, alpha=0.5, ax=ax)
    ax.set_title("Tenure distribution by churn (density)")
    ax.set_xlabel("Tenure (months)")
    return _save(fig, "02_tenure_distribution.png")


def charges_box(df: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    sns.boxplot(data=df, x="Churn", y="MonthlyCharges", hue="Churn",
                palette={0: ACCENT, 1: RED}, showfliers=False, legend=False, ax=ax)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Stayed", "Churned"])
    ax.set_title("Monthly charges by churn")
    ax.set_xlabel("")
    return _save(fig, "03_monthly_charges_box.png")


def churn_by_internet(table: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    sns.barplot(data=table, x="InternetService", y="churn_rate_pct", color=NAVY, ax=ax)
    ax.set_title("Churn rate by internet service")
    ax.set_xlabel("")
    ax.set_ylabel("Churn %")
    ax.bar_label(ax.containers[0], fmt="%.1f%%", fontsize=9)
    return _save(fig, "04_churn_by_internet.png")


def tenure_bands(table: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    sns.lineplot(data=table, x="tenure_band", y="churn_rate_pct", marker="o", color=NAVY, ax=ax)
    ax.set_title("Churn rate by tenure band")
    ax.set_xlabel("")
    ax.set_ylabel("Churn %")
    return _save(fig, "05_churn_by_tenure_band.png")


def effect_sizes(tests: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=tests, y="factor", x="cramers_v", color=ACCENT, ax=ax)
    ax.set_title("Association strength with churn (Cramer's V)")
    ax.set_ylabel("")
    ax.set_xlabel("Cramer's V")
    return _save(fig, "06_factor_effects.png")


def payment_method(table: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.4))
    sns.barplot(data=table, x="PaymentMethod", y="churn_rate_pct", color=ACCENT, ax=ax)
    ax.set_title("Churn rate by payment method")
    ax.set_xlabel("")
    ax.set_ylabel("Churn %")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    return _save(fig, "07_churn_by_payment.png")


def odds_ratios(model: pd.DataFrame) -> Path:
    data = model.drop(index="const", errors="ignore").reset_index().rename(columns={"index": "factor"})
    fig, ax = plt.subplots(figsize=(7, 3.4))
    colors = [RED if v > 1 else ACCENT for v in data["odds_ratio"]]
    ax.barh(data["factor"], data["odds_ratio"], color=colors)
    ax.axvline(1, color="black", linewidth=0.9)
    ax.set_title("Logistic regression: odds ratios (>1 = more churn)")
    ax.set_xlabel("Odds ratio")
    return _save(fig, "08_odds_ratios.png")


def make_all(tables: dict, tests: pd.DataFrame, model: pd.DataFrame, df: pd.DataFrame) -> list[Path]:
    return [
        churn_by_contract(tables["contract"]),
        tenure_distribution(df),
        charges_box(df),
        churn_by_internet(tables["internet"]),
        tenure_bands(tables["tenure_band"]),
        effect_sizes(tests),
        payment_method(tables["payment"]),
        odds_ratios(model),
    ]
