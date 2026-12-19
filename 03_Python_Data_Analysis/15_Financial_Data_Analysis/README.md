<div align="center">

# 📉 Financial Data Analysis

### A modular Python analysis of daily equity prices (AAPL 506 days, TSLA 756 days) — risk/return profiles, drawdowns, moving averages, return anomalies (|z| > 3), rolling volatility and cross-asset correlation, with tested code and 9 generated charts.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20NumPy%20%C2%B7%20Matplotlib%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-7%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 15 of the 50-project portfolio (last of the Python category). It analyses daily OHLCV prices for two technology stocks and computes what an equity analyst cares about: return, volatility, drawdown, anomaly days and correlation. It also shows real-world cleaning: one file had a junk date row, comma-formatted volumes, ticker-prefixed columns and a different date format.

## 🎯 Business Problem

- How do these two assets compare on risk and return?
- How deep were their drawdowns?
- Which days moved more than 3 standard deviations, and up or down?
- Do they move together (portfolio diversification question)?
- Did volatility change between the first and second half of the period?

## 🎯 Objectives

- Clean and validate two real price files.
- Compute risk/return metrics per asset.
- Detect anomalies and compare periods.
- Measure cross-asset correlation on overlapping days.
- Deliver tested code and charts.

## ❓ Business Questions

1. What are total return, CAGR and annualised volatility?
2. What was the maximum drawdown?
3. How many anomaly days exist?
4. What is the AAPL–TSLA return correlation?
5. Does volatility differ between halves of the period?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Files | `Dataset/raw/aapl_daily.csv` (506 rows after cleaning), `tsla_daily.csv` (756) |
| Source | Plotly public datasets repository: `finance-charts-apple.csv`, `tesla-stock-price.csv` |
| URL | https://github.com/plotly/datasets |
| Columns | date, open, high, low, close, volume (+ adjusted in AAPL) |
| Period | AAPL 2015-02-17 → 2017-02-16 · TSLA 2015-10-15 → 2018-10-15 |
| Overlap | 337 trading days |

### Data quality issues found and fixed
| Issue | File | Fix |
|---|---|---|
| 1 row with a time (`11:34`) instead of a date | TSLA | dropped (documented) |
| Volume as text with thousands separators | TSLA | parsed to numeric |
| Columns prefixed with the ticker (`AAPL.Close`) | AAPL | prefix stripped |
| Mixed date formats (`2015-02-17` vs `2015/10/19`) | both | parsed with `format="mixed"` |
| Rows newest-first | TSLA | re-sorted ascending |

## 🛠 Technologies

Python 3.13 · pandas · NumPy · Matplotlib · Seaborn · pytest · Jupyter.

## 📁 Folder Structure

```text
15_Financial_Data_Analysis/
├── Dataset/raw/            # aapl_daily.csv, tsla_daily.csv (committed)
├── src/
│   ├── data_loader.py      # cleaning + derived returns / drawdown / MAs
│   ├── analysis.py         # risk-return, anomalies, periods, correlation
│   └── visualization.py    # 9 charts
├── notebooks/financial_analysis.ipynb   (executed)
├── outputs/
│   ├── charts/             # 9 PNGs
│   ├── processed_data/     # processed series + anomaly tables
│   └── reports/analysis_summary.md
├── tests/test_analysis.py  # 7 tests
├── run_analysis.py
├── requirements.txt
└── README.md
```

---

## 🔬 Analysis Methodology

1. Load and clean each ticker (documented rules), compute daily returns, cumulative max, drawdown, 20/50-day moving averages.
2. Risk/return summary: total return, CAGR (annualised), annualised volatility (σ_daily × √252), best/worst day, max drawdown.
3. Anomaly detection: |z-score of daily return| > 3.
4. Period comparison: first half vs second half (average return and volatility).
5. Correlation: Pearson r on the intersection of trading dates.
6. 20-day rolling volatility for both series.

---

## 📈 Key Results (verified run output)

| Metric | AAPL | TSLA |
|---|---:|---:|
| Trading days | 506 | 756 |
| Period | 2015-02-17 → 2017-02-16 | 2015-10-15 → 2018-10-15 |
| Start → end close | $127.83 → $135.35 | $221.31 → $259.59 |
| Total return | **+5.9%** | **+17.3%** |
| CAGR | 2.9% | 5.5% |
| Annualised volatility | **24.3%** | **44.0%** |
| Best / worst day | +6.5% / −6.6% | +17.3% / −13.9% |
| Max drawdown | **−32.1%** | **−40.1%** |

**Correlation (337 overlapping days, 2015-10-16 → 2017-02-16): r = 0.217**

## 🔑 Key Findings

1. **TSLA was ~1.8× more volatile** than AAPL (44.0% vs 24.3% annualised) for a higher return (+17.3% vs +5.9%).
2. **Both suffered severe drawdowns** (−32% AAPL, −40% TSLA) - a reminder that end-of-period returns hide the path.
3. **Weak correlation (0.217)**: the two assets moved largely independently in the overlap, so holding both would have diversified risk.
4. TSLA's extreme days are far larger (+17.3% / −13.9%) than AAPL's (+6.5% / −6.6%), consistent with its volatility.
5. The 3σ anomaly list is short - most extreme days are within 3σ of these fat-tailed return distributions.

## 💼 Business Recommendations

1. Judge assets on risk-adjusted return, not return alone (AAPL's 2.9% CAGR came with 24% vol too).
2. Pair weakly correlated assets (r = 0.22) for portfolio diversification.
3. Use drawdown limits as a risk control - both assets lost a third from peak.
4. Re-run the analysis on longer windows before making allocation decisions.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\03_Python_Data_Analysis\15_Financial_Data_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/plotly/datasets/master/finance-charts-apple.csv" -OutFile "Dataset\raw\aapl_daily.csv"
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/plotly/datasets/master/tesla-stock-price.csv" -OutFile "Dataset\raw\tsla_daily.csv"
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/financial_analysis.ipynb"
```

## 📋 Results

7 tests pass; the notebook executes end-to-end; 9 charts and processed tables are written deterministically.

## ⚠️ Limitations

- Short, non-overlapping periods (AAPL ends 2017-02, TSLA 2018-10); the correlation window is 337 days.
- Close prices only (no dividends, splits are as-reported in the source).
- Past prices do not predict future returns; this is descriptive, not investment advice.
- Yahoo/Stooq/FRED were inaccessible in this environment; the Plotly mirror was used and verified.

## 🚀 Future Improvements

- Portfolio optimisation (Markowitz) on a larger universe.
- GARCH volatility modelling.
- Value-at-Risk backtesting.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
