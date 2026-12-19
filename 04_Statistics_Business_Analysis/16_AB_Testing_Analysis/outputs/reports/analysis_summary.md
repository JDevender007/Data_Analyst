# A/B Testing Analysis - summary

## Experiment
- Control: gate_30 (status quo) | Treatment: gate_40
- Players: 90,189 (control 44,700 / treatment 45,489)

## Sample ratio mismatch (SRM) check

- control_n: 44700
- treatment_n: 45489
- imbalance_pct: 0.87
- chi2: 6.902
- p_value: 0.0086
- srm_detected: True

## 1-day retention

- metric: retention_1
- control_rate: 0.4482
- treatment_rate: 0.4423
- absolute_diff_pp: -0.59
- relative_lift_pct: -1.32
- ci95_diff_pp: (np.float64(-1.24), np.float64(0.06))
- z_stat: -1.784
- p_value: 0.0744
- significant: False
- cohens_h: -0.0119

## 7-day retention

- metric: retention_7
- control_rate: 0.1902
- treatment_rate: 0.182
- absolute_diff_pp: -0.82
- relative_lift_pct: -4.31
- ci95_diff_pp: (np.float64(-1.33), np.float64(-0.31))
- z_stat: -3.164
- p_value: 0.0016
- significant: True
- cohens_h: -0.0211

## Power analysis (7-day retention)

- metric: retention_7
- n_per_arm: 44700
- baseline_pct: 19.02
- mde_cohens_h: 0.0187
- mde_pp_approx: 0.74
- achieved_power_for_observed: 0.883

## Game rounds

| group | count | mean | median | max |
|---|---:|---:|---:|---:|
| gate_30 | 44700 | 52.5 | 17.0 | 49854 |
| gate_40 | 45489 | 51.3 | 16.0 | 2640 |

- Mann-Whitney: U = 1009027049.5, p = 0.0502 (significant: False)

## Extreme players

- user 6390605: 49,854 rounds
- user 871500: 2,961 rounds
- user 3271615: 2,640 rounds

## Charts

- `outputs/charts/01_group_sizes.png`
- `outputs/charts/02_retention_ci.png`
- `outputs/charts/03_rounds_distribution.png`
- `outputs/charts/04_retention_by_rounds.png`
- `outputs/charts/05_difference_ci.png`
- `outputs/charts/06_power_curve.png`