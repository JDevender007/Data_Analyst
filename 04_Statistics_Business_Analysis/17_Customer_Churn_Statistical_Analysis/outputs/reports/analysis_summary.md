# Customer Churn Statistical Analysis - summary

## Key metrics

- customers: 7043
- churned: 1869
- churn_rate_pct: 26.54
- avg_tenure_months: 32.4
- avg_monthly_charges: 64.76
- avg_total_charges: 2283.3
- monthly_revenue_at_risk: 139130.85

## Chi-square tests (target: churn)

| Factor | chi2 | p-value | Significant | Cramer's V |
|---|---:|---:|---|---:|
| Contract | 1184.6 | 5.86e-258 | True | 0.41 |
| InternetService | 732.3 | 9.57e-160 | True | 0.322 |
| PaymentMethod | 648.1 | 3.68e-140 | True | 0.303 |
| PaperlessBilling | 258.3 | 4.07e-58 | True | 0.191 |
| Dependents | 189.1 | 4.92e-43 | True | 0.164 |
| Partner | 158.7 | 2.14e-36 | True | 0.15 |
| SeniorCitizen | 159.4 | 1.51e-36 | True | 0.15 |

## Monthly charges (Welch t-test)

- mean_churned: 74.44
- mean_stayed: 61.27
- difference: 13.18
- t_stat: 18.41
- p_value: 8.59e-73
- cohens_d: 0.47

## Tenure (Mann-Whitney)

- median_churned: 10.0
- median_stayed: 38.0
- u_stat: 2515538.0
- p_value: 2.42e-208

## Correlations with churn

- tenure: -0.352
- TotalCharges: -0.199
- MonthlyCharges: 0.193
- SeniorCitizen: 0.151

## Logistic regression (churn ~ tenure + charges + contract)

- pseudo R²: 0.246

| Term | Odds ratio | p-value |
|---|---:|---:|
| const | 0.027 | 3.41e-85 |
| tenure | 0.965 | 1.23e-68 |
| MonthlyCharges | 1.029 | 8.2e-100 |
| is_month_to_month | 7.558 | 4.26e-34 |
| is_one_year | 2.612 | 2.72e-08 |

## Charts

- `outputs/charts/01_churn_by_contract.png`
- `outputs/charts/02_tenure_distribution.png`
- `outputs/charts/03_monthly_charges_box.png`
- `outputs/charts/04_churn_by_internet.png`
- `outputs/charts/05_churn_by_tenure_band.png`
- `outputs/charts/06_factor_effects.png`
- `outputs/charts/07_churn_by_payment.png`
- `outputs/charts/08_odds_ratios.png`