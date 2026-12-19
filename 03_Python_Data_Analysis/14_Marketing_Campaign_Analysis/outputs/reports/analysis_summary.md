# Marketing Campaign Analysis - summary

## Funnel

- contacted: 41188
- subscribed: 4640
- conversion_pct: 11.27
- avg_contacts_per_customer: 2.57
- median_call_minutes: 3.0

## Chi-square tests (target: subscription)

| Factor | chi2 | p-value | Significant | Cramer's V |
|---|---:|---:|---|---:|
| poutcome | 4230.5 | 0 | True | 0.32 |
| month | 3101.1 | 0 | True | 0.274 |
| job | 961.2 | 4.19e-199 | True | 0.153 |
| contact | 862.3 | 1.53e-189 | True | 0.145 |
| campaign_band | 202.2 | 1.42e-43 | True | 0.07 |
| housing | 5.7 | 0.0583 | False | 0.012 |
| loan | 1.1 | 0.579 | False | 0.005 |

## Call duration (descriptive)

- mean_subscribed: 9.22
- mean_not: 3.68
- difference_minutes: 5.54
- t_stat: 55.49
- p_value: 0.0
- cohens_d: 1.04

## Conversion by channel

| Channel | Customers | Converted | Conversion % |
|---|---:|---:|---:|
| cellular | 26144 | 3853 | 14.74 |
| telephone | 15044 | 787 | 5.23 |

## Charts

- `outputs/charts/01_channel_conversion.png`
- `outputs/charts/02_monthly_campaign.png`
- `outputs/charts/03_previous_outcome.png`
- `outputs/charts/04_campaign_effort.png`
- `outputs/charts/05_duration_profile.png`
- `outputs/charts/06_factor_effects.png`
- `outputs/charts/07_funnel.png`
- `outputs/charts/08_job_conversion.png`