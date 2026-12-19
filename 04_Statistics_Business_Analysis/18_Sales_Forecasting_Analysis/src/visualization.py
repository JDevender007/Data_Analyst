"""Charts for the forecasting analysis (Matplotlib / Seaborn)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from statsmodels.tsa.seasonal import seasonal_decompose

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


def _x(series: pd.Series):
    return series.index.to_timestamp()


def series_with_splits(series: pd.Series, train, val, test) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(_x(series), series.values, color=NAVY, linewidth=1.4)
    for part, color, label in ((train, ACCENT, "train"), (val, GREEN, "validation"), (test, RED, "test")):
        ax.plot(_x(part), part.values, color=color, linewidth=2.4, label=label)
    ax.set_title("Monthly sales with time-ordered splits")
    ax.set_ylabel("Sales")
    ax.legend()
    return _save(fig, "01_series_splits.png")


def decomposition(series: pd.Series) -> Path:
    dec = seasonal_decompose(series, model="additive", period=12)
    fig, axes = plt.subplots(4, 1, figsize=(9, 6.4), sharex=True)
    for ax, (name, comp) in zip(axes, (("Observed", dec.observed), ("Trend", dec.trend),
                                      ("Seasonal", dec.seasonal), ("Residual", dec.resid))):
        ax.plot(_x(comp.dropna()), comp.dropna().values, color=NAVY if name != "Residual" else RED, linewidth=1.2)
        ax.set_ylabel(name, fontsize=8)
        ax.tick_params(labelsize=7)
    axes[0].set_title("Additive decomposition (trend / 12-month seasonality / residual)")
    return _save(fig, "02_decomposition.png")


def validation_forecasts(actual: pd.Series, forecasts: dict[str, pd.Series]) -> Path:
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(_x(actual), actual.values, color="black", linewidth=2.4, marker="o", label="actual")
    palette = [ACCENT, GREEN, RED, "#8FAADC", "#B4C7E7", "#C55A11", "#7030A0"]
    for (name, fc), color in zip(forecasts.items(), palette):
        ax.plot(_x(fc), fc.values, linestyle="--", linewidth=1.4, color=color, label=name)
    ax.set_title("Validation window: all model forecasts vs actual")
    ax.set_ylabel("Sales")
    ax.legend(fontsize=7, ncol=2)
    return _save(fig, "03_validation_forecasts.png")


def test_forecast(actual: pd.Series, forecast: pd.Series, model_name: str) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.plot(_x(actual), actual.values, color="black", linewidth=2.2, marker="o", label="actual (test)")
    ax.plot(_x(forecast), forecast.values, color=RED, linewidth=2, linestyle="--", marker="s",
            label=f"forecast: {model_name}")
    ax.set_title("Held-out test forecast (winner refit on train + validation)")
    ax.set_ylabel("Sales")
    ax.legend()
    return _save(fig, "04_test_forecast.png")


def mape_comparison(validation: pd.DataFrame, test_row: pd.Series | None) -> Path:
    data = validation.dropna(subset=["MAPE"])
    fig, ax = plt.subplots(figsize=(8, 3.6))
    sns.barplot(data=data, y="model", x="MAPE", color=ACCENT, ax=ax)
    if test_row is not None:
        ax.scatter([test_row["MAPE"]], [test_row["model"]], color=RED, zorder=3, s=60, label="test MAPE (winner)")
        ax.legend()
    ax.set_title("Validation MAPE by model (lower is better)")
    ax.set_ylabel("")
    ax.set_xlabel("MAPE %")
    return _save(fig, "05_mape_comparison.png")


def yoy_overlay(series: pd.Series) -> Path:
    fig, ax = plt.subplots(figsize=(8, 3.6))
    frame = pd.DataFrame({"year": series.index.year, "month": series.index.month, "sales": series.values})
    palette = [NAVY, ACCENT, GREEN, RED]
    for (year, sub), color in zip(frame.groupby("year"), palette):
        ax.plot(sub["month"], sub["sales"], marker="o", markersize=3, color=color, label=str(year))
    ax.set_title("Sales by month, one line per year (seasonality view)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    ax.legend(title="")
    return _save(fig, "06_yoy_overlay.png")


def make_all(series, train, val, test, forecasts, best_name, best_forecast, validation, test_row) -> list[Path]:
    return [
        series_with_splits(series, train, val, test),
        decomposition(series),
        validation_forecasts(val, forecasts),
        test_forecast(test, best_forecast, best_name),
        mape_comparison(validation, test_row),
        yoy_overlay(series),
    ]
