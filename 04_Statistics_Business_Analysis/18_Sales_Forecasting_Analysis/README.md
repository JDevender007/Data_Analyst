<div align="center">

# 🔮 Sales Forecasting Analysis

### A time-series forecasting project on 48 months of retail sales — trend/seasonality decomposition, naive baselines, Holt-Winters, SARIMA and a lag-feature Random Forest, compared with time-ordered train/validation/test splits and scored with MAE, RMSE and MAPE.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20statsmodels%20%C2%B7%20scikit--learn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-8%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 18 of the 50-project portfolio (last of the Statistics category). It forecasts monthly retail sales with a professional evaluation discipline: **never a random split** for time series, always baseline models, compare on validation, refit the winner, report the held-out test score once.

## 🎯 Business Problem

Sales planning needs a defensible forecast:

- How seasonal is the business, and how strong is the trend?
- Which method actually beats a naive guess?
- How wrong is the best model likely to be (in %)?

## 🎯 Objectives

- Decompose the series (trend / seasonality / residual).
- Establish naive and seasonal-naive baselines.
- Compare classical (Holt-Winters, SARIMA) and ML (Random Forest lags) models.
- Select on validation, report on test.
- Document limitations.

## ❓ Business Questions

1. Is there a trend and a repeating 12-month pattern?
2. How much better is a real model than "same as last month/year"?
3. What MAPE should planning assume?
4. Does an ML model beat classical smoothing here?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/monthly_sales.csv` (+ the Superstore xlsx source) |
| Source | Superstore retail sample (same public extract as Project 13) |
| Granularity | Monthly, 48 consecutive months (2014-01 → 2017-12) |
| Target | Monthly sales (total $2,297,200.84) |

## 🛠 Technologies

Python 3.13 · pandas · NumPy · statsmodels (ExponentialSmoothing, SARIMAX, seasonal_decompose) · scikit-learn (RandomForestRegressor) · Matplotlib · Seaborn · pytest · Jupyter.

## 📁 Folder Structure

```text
18_Sales_Forecasting_Analysis/
├── Dataset/raw/           # monthly_sales.csv + source xlsx
├── src/
│   ├── data_loader.py     # contiguous-month validation
│   ├── models.py          # baselines, HW, SARIMA, RF, metrics, splits
│   └── visualization.py   # 6 charts
├── Scripts/prepare_series.py
├── notebooks/sales_forecasting.ipynb   (executed)
├── outputs/charts/        # 6 PNGs
├── outputs/processed_data/
├── outputs/reports/analysis_summary.md
├── tests/test_models.py   # 8 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

- **Split (time-ordered):** train = first 36 months · validation = next 6 · test = last 6.
- **Baselines:** naive, seasonal naive (12), moving average (3).
- **Classical:** Holt-Winters additive and multiplicative; SARIMA(1,1,1)(1,1,1,12).
- **ML:** Random Forest on lag features (t−1, −2, −3, −12, rolling 3) with recursive prediction.
- **Metrics:** MAE, RMSE, MAPE. **Rule:** lowest validation MAPE → refit on train+validation → one test score.

---

## 📈 Key Results (verified run output)

### Validation scores
| Model | MAE | RMSE | MAPE % |
|---|---:|---:|---:|
| **Holt-Winters (multiplicative)** | **8,063** | 11,587 | **20.10** |
| Random forest (lags) | 9,711 | 11,472 | 22.74 |
| Seasonal naive | 10,476 | 13,113 | 23.65 |
| Holt-Winters (additive) | 9,964 | 11,350 | 28.16 |
| SARIMA(1,1,1)(1,1,1,12) | 12,436 | 14,610 | 35.40 |
| Moving average (3) | 35,881 | 37,938 | 107.03 |
| Naive | 54,181 | 55,565 | 155.16 |

### Held-out test (winner refit)
| Metric | Value |
|---|---:|
| MAE | $15,471 |
| RMSE | $17,818 |
| **MAPE** | **19.41%** |

## 🔑 Key Findings

1. **Seasonality dominates** - the multiplicative Holt-Winters fits best (seasonal swings grow with the level).
2. **Real models crush baselines**: 20.1% MAPE vs 155% naive and 23.7% seasonal naive.
3. **The ML model is competitive but not better** (22.7%) - 36 training points is too few for lag features.
4. **SARIMA underperforms** (35.4%): the series is too short to estimate seasonal ARMA reliably (statsmodels warned; reported, not hidden).
5. **Test MAPE 19.4%** matches validation: plan with ±20% error, not ±5%.

## 💼 Business Recommendations

1. Use Holt-Winters (multiplicative) as the monthly planning baseline; re-validate quarterly.
2. Plan with an error band of ≈ ±20%, never a point estimate alone.
3. Collect more history before trusting ML/SARIMA.
4. Always show seasonal-naive as the "do nothing" benchmark.
5. Investigate the Q4 seasonal driver for stock and staffing.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\04_Statistics_Business_Analysis\18_Sales_Forecasting_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python Scripts\prepare_series.py
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/sales_forecasting.ipynb"
```

## 📋 Results

8 tests pass; the notebook executes end-to-end; 6 charts and a summary report are generated deterministically.

## ⚠️ Limitations

- 48 monthly points is short for seasonal models (the SARIMA warning is documented).
- One series, one retailer; no exogenous drivers (price, promotions, holidays).
- Recursive RF forecasting compounds its own errors.
- MAPE weights small months heavily.

## 🚀 Future Improvements

- SARIMAX with exogenous regressors.
- Rolling-origin cross-validation.
- Probabilistic forecasts (prediction intervals).
- Gradient boosting with richer history (Project 49).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
