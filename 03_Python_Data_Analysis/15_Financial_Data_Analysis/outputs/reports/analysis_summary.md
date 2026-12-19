# Financial Data Analysis - summary

## Risk / return profile

| Metric | AAPL | TSLA |
|---|---:|---:|
| start | 2015-02-17 | 2015-10-15 |
| end | 2017-02-16 | 2018-10-15 |
| trading_days | 506 | 756 |
| start_close | 127.83 | 221.31 |
| end_close | 135.35 | 259.59 |
| total_return_pct | 5.9 | 17.3 |
| cagr_pct | 2.9 | 5.5 |
| ann_volatility_pct | 24.3 | 44.0 |
| best_day_pct | 6.5 | 17.3 |
| worst_day_pct | -6.6 | -13.9 |
| max_drawdown_pct | -32.1 | -40.1 |

## Correlation (overlap period)

- overlap_days: 337
- overlap_from: 2015-10-16
- overlap_to: 2017-02-16
- pearson_r: 0.217

## AAPL period comparison

| Period | From | To | Avg daily return % | Volatility % |
|---|---|---|---:|---:|
| first half | 2015-02-17 | 2016-02-17 | -0.09 | 1.73 |
| second half | 2016-02-18 | 2017-02-16 | 0.136 | 1.29 |

## Anomalies (|z| > 3)

- AAPL: 8 days
- TSLA: 12 days

## Charts

- `outputs/charts/01_aapl_price_ma.png`
- `outputs/charts/02_tsla_price_ma.png`
- `outputs/charts/03_aapl_drawdown.png`
- `outputs/charts/04_tsla_drawdown.png`
- `outputs/charts/05_return_distribution.png`
- `outputs/charts/06_aapl_anomalies.png`
- `outputs/charts/07_aapl_monthly_returns.png`
- `outputs/charts/08_correlation_scatter.png`
- `outputs/charts/09_rolling_volatility.png`