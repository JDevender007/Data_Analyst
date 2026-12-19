"""End-to-end sales forecasting analysis (Superstore monthly sales).

Run from the project root:
    python run_analysis.py
"""
import pandas as pd

from src.data_loader import load_monthly, PROJECT_ROOT
from src import models, visualization

REPORT = PROJECT_ROOT / "outputs" / "reports" / "analysis_summary.md"
PROCESSED = PROJECT_ROOT / "outputs" / "processed_data"


def main() -> None:
    series = load_monthly()
    train, val, test = models.split(series)

    # 1. compare everything on the validation window
    validation = models.evaluate(train, val)
    best_name = validation.iloc[0]["model"]

    # 2. forecast each model on the validation window for the chart
    forecasts = {}
    for name, fn in models.MODELS.items():
        try:
            forecasts[name] = pd.Series(fn(train, len(val)), index=val.index)
        except Exception:
            continue

    # 3. refit the winner on train + validation, score once on the test window
    train_full = pd.concat([train, val])
    best_forecast = models.forecast_best(train_full, test, best_name)
    test_row = pd.Series({"model": best_name, **models.metrics(test.values, best_forecast.values)})

    charts = visualization.make_all(series, train, val, test, forecasts, best_name,
                                    best_forecast, validation, test_row)

    PROCESSED.mkdir(parents=True, exist_ok=True)
    validation.to_csv(PROCESSED / "validation_scores.csv", index=False)
    best_forecast.rename("forecast").to_csv(PROCESSED / "test_forecast.csv")
    series.to_frame().to_csv(PROCESSED / "monthly_series.csv")

    lines = ["# Sales Forecasting Analysis - summary", "",
             f"- series: {len(series)} months ({series.index.min()} -> {series.index.max()})",
             f"- split: train {len(train)} | validation {len(val)} | test {len(test)}", "",
             "## Validation scores (sorted by MAPE)", "",
             "| Model | MAE | RMSE | MAPE % |", "|---|---:|---:|---:|"]
    lines += [f"| {r.model} | {r.MAE} | {r.RMSE} | {r.MAPE} |" for r in validation.itertuples()]
    lines += ["", f"**Winner by validation MAPE: {best_name}**", "",
              "## Held-out test score (winner refit on train + validation)", "",
              f"- MAE: {test_row['MAE']} | RMSE: {test_row['RMSE']} | MAPE: {test_row['MAPE']}%", "",
              "## Charts", ""]
    lines += [f"- `{p.relative_to(PROJECT_ROOT).as_posix()}`" for p in charts]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nreport: {REPORT}")


if __name__ == "__main__":
    main()
