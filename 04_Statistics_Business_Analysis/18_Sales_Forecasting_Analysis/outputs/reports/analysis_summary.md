# Sales Forecasting Analysis - summary

- series: 48 months (2014-01 -> 2017-12)
- split: train 36 | validation 6 | test 6

## Validation scores (sorted by MAPE)

| Model | MAE | RMSE | MAPE % |
|---|---:|---:|---:|
| Holt-Winters (multiplicative) | 8062.9 | 11587.2 | 20.1 |
| Random forest (lags) | 9711.2 | 11472.1 | 22.74 |
| Seasonal naive | 10475.9 | 13112.6 | 23.65 |
| Holt-Winters (additive) | 9963.9 | 11350.3 | 28.16 |
| SARIMA(1,1,1)(1,1,1,12) | 12436.1 | 14610.2 | 35.4 |
| Moving average (3) | 35881.4 | 37938.4 | 107.03 |
| Naive | 54180.8 | 55564.5 | 155.16 |

**Winner by validation MAPE: Holt-Winters (multiplicative)**

## Held-out test score (winner refit on train + validation)

- MAE: 15471.2 | RMSE: 17818.4 | MAPE: 19.41%

## Charts

- `outputs/charts/01_series_splits.png`
- `outputs/charts/02_decomposition.png`
- `outputs/charts/03_validation_forecasts.png`
- `outputs/charts/04_test_forecast.png`
- `outputs/charts/05_mape_comparison.png`
- `outputs/charts/06_yoy_overlay.png`