"""Charts for the marketing campaign analysis (Matplotlib / Seaborn)."""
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
GREEN = "#548235"

sns.set_theme(style="whitegrid", font_scale=0.9)
plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold", "axes.titlesize": 11})


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def channel(ch: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    sns.barplot(data=ch, x="contact", y="conversion_pct", color=ACCENT, ax=ax)
    ax.set_title("Conversion rate by contact channel")
    ax.set_xlabel("")
    ax.set_ylabel("Conversion %")
    ax.bar_label(ax.containers[0], fmt="%.1f%%", fontsize=9)
    return _save(fig, "01_channel_conversion.png")


def month(m: pd.DataFrame) -> Path:
    fig, ax1 = plt.subplots(figsize=(8, 3.6))
    sns.barplot(data=m, x="month", y="customers", color="#B4C7E7", ax=ax1)
    ax1.set_ylabel("Contacts")
    ax2 = ax1.twinx()
    ax2.plot(m["month"], m["conversion_pct"], color=GREEN, marker="o", linewidth=1.8)
    ax2.set_ylabel("Conversion %", color=GREEN)
    ax1.set_title("Contacts and conversion by month")
    ax1.set_xlabel("")
    return _save(fig, "02_monthly_campaign.png")


def previous(p: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    sns.barplot(data=p, x="poutcome", y="conversion_pct", color=NAVY, ax=ax)
    ax.set_title("Conversion by previous campaign outcome")
    ax.set_xlabel("")
    ax.set_ylabel("Conversion %")
    ax.bar_label(ax.containers[0], fmt="%.1f%%", fontsize=9)
    return _save(fig, "03_previous_outcome.png")


def effort(e: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    sns.barplot(data=e, x="campaign_band", y="conversion_pct", color=ACCENT, ax=ax)
    ax.set_title("Conversion by number of contacts in this campaign")
    ax.set_xlabel("")
    ax.set_ylabel("Conversion %")
    ax.bar_label(ax.containers[0], fmt="%.1f%%", fontsize=9)
    return _save(fig, "04_campaign_effort.png")


def duration(d: pd.DataFrame) -> Path:
    data = pd.read_csv(PROJECT_ROOT / "outputs" / "processed_data" / "duration_raw.csv")
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    sns.boxplot(data=data, x="subscribed", y="duration_min", ax=ax, showfliers=False,
                hue="subscribed", palette=[ACCENT, GREEN], legend=False)
    ax.set_title("Call duration by outcome (outliers hidden)")
    ax.set_xlabel("")
    ax.set_ylabel("Minutes")
    return _save(fig, "05_duration_profile.png")


def tests_effect(tests: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7, 3.6))
    sns.barplot(data=tests, y="factor", x="cramers_v", color=NAVY, ax=ax)
    ax.set_title("Association strength with subscription (Cramer's V)")
    ax.set_ylabel("")
    ax.set_xlabel("Cramer's V")
    return _save(fig, "06_factor_effects.png")


def funnel(f: dict) -> Path:
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    values = [f["contacted"], f["subscribed"]]
    labels = [f"Contacted\n{f['contacted']:,}", f"Subscribed\n{f['subscribed']:,}"]
    ax.barh([1, 0], values, color=[NAVY, GREEN])
    ax.set_yticks([1, 0])
    ax.set_yticklabels(labels)
    ax.set_title(f"Campaign funnel - {f['conversion_pct']}% conversion")
    ax.set_xlim(0, values[0] * 1.05)
    return _save(fig, "07_funnel.png")


def jobs(j: pd.DataFrame) -> Path:
    data = j.sort_values("conversion_pct").tail(10)
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(data=data, y="job", x="conversion_pct", color=ACCENT, ax=ax)
    ax.set_title("Top 10 job categories by conversion")
    ax.set_ylabel("")
    ax.set_xlabel("Conversion %")
    return _save(fig, "08_job_conversion.png")


def make_all(tables: dict, funnel_data: dict, tests: pd.DataFrame) -> list[Path]:
    return [
        channel(tables["channels"]),
        month(tables["monthly"]),
        previous(tables["previous"]),
        effort(tables["effort"]),
        duration(tables["duration"]),
        tests_effect(tests),
        funnel(funnel_data),
        jobs(tables["jobs"]),
    ]
