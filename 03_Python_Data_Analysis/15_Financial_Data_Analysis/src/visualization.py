"""Charts for the financial analysis (Matplotlib / Seaborn)."""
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


def price_with_ma(prices: pd.DataFrame, ticker: str, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(prices["date"], prices["close"], color=NAVY, linewidth=1.4, label="Close")
    ax.plot(prices["date"], prices["ma20"], color=ACCENT, linewidth=1, label="MA 20")
    ax.plot(prices["date"], prices["ma50"], color="#B4C7E7", linewidth=1, label="MA 50")
    ax.set_title(f"{ticker} close price with moving averages")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    return _save(fig, name)


def drawdown(prices: pd.DataFrame, ticker: str, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.fill_between(prices["date"], prices["drawdown"] * 100, 0, color=RED, alpha=0.4)
    ax.plot(prices["date"], prices["drawdown"] * 100, color=RED, linewidth=1)
    ax.set_title(f"{ticker} drawdown from running peak")
    ax.set_ylabel("%")
    return _save(fig, name)


def return_distribution(aapl: pd.DataFrame, tsla: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    sns.histplot(aapl["daily_return"].dropna() * 100, bins=50, color=ACCENT, alpha=0.55, label="AAPL", ax=ax)
    sns.histplot(tsla["daily_return"].dropna() * 100, bins=50, color=RED, alpha=0.45, label="TSLA", ax=ax)
    ax.set_title("Daily return distribution (%)")
    ax.set_xlabel("Daily return %")
    ax.legend()
    return _save(fig, "05_return_distribution.png")


def anomalies(prices: pd.DataFrame, anomalies_df: pd.DataFrame, ticker: str, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.plot(prices["date"], prices["close"], color=NAVY, linewidth=1.2)
    up = anomalies_df[anomalies_df["direction"] == "spike up"]
    down = anomalies_df[anomalies_df["direction"] == "drop"]
    ax.scatter(up["date"], up["close"], color=GREEN, zorder=3, s=30, label="spike up (>3σ)")
    ax.scatter(down["date"], down["close"], color=RED, zorder=3, s=30, label="drop (>3σ)")
    ax.set_title(f"{ticker} close with return anomalies (|z| > 3)")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    return _save(fig, name)


def monthly_bars(monthly: pd.DataFrame, ticker: str, name: str) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.2))
    colors = [GREEN if v >= 0 else RED for v in monthly["monthly_return_pct"]]
    ax.bar(monthly["date"].dt.strftime("%Y-%m"), monthly["monthly_return_pct"], color=colors)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title(f"{ticker} monthly returns (%)")
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(monthly["date"].dt.strftime("%Y-%m"), rotation=60, ha="right", fontsize=6)
    return _save(fig, name)


def correlation_scatter(merged: pd.DataFrame, corr: float) -> Path:
    plot = merged.assign(aapl=merged["aapl"] * 100, tsla=merged["tsla"] * 100)
    fig, ax = plt.subplots(figsize=(6.4, 4))
    sns.scatterplot(data=plot, x="aapl", y="tsla", color=ACCENT, alpha=0.6, ax=ax)
    sns.regplot(data=plot, x="aapl", y="tsla", scatter=False, color=NAVY, ax=ax)
    ax.set_title(f"AAPL vs TSLA daily returns (r = {corr})")
    ax.set_xlabel("AAPL daily return %")
    ax.set_ylabel("TSLA daily return %")
    return _save(fig, "08_correlation_scatter.png")


def rolling_vol(vol_a: pd.DataFrame, vol_t: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.plot(vol_a["date"], vol_a["rolling_vol_pct"], color=ACCENT, linewidth=1.2, label="AAPL")
    ax.plot(vol_t["date"], vol_t["rolling_vol_pct"], color=RED, linewidth=1.2, label="TSLA")
    ax.set_title("20-day rolling volatility (%)")
    ax.legend()
    return _save(fig, "09_rolling_volatility.png")
