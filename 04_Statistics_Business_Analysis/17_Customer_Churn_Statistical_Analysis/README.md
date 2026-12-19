<div align="center">

# 📉 Customer Churn Statistical Analysis

### A statistical study of 7,043 telecom customers (26.5% churn, $139K monthly revenue at risk) — chi-square driver tests with effect sizes, Welch t-tests, Mann-Whitney tenure tests, correlation analysis and a logistic regression (pseudo-R² 0.246).

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20SciPy%20%C2%B7%20statsmodels%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-8%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 17 of the 50-project portfolio (Statistics category). It analyses the IBM Telco churn dataset and separates *which* factors are statistically related to churn from *how strongly* - using effect sizes, confidence-aware tests and a multivariable model, not just p-values.

## 🎯 Business Problem

One in four customers churns (1,869 of 7,043), putting $139,131 of monthly revenue at risk. Retention budget needs to be aimed at the true drivers:

- Which customer attributes are statistically associated with churn?
- How strong is each association?
- Do churned customers differ in what they pay and how long they stay?
- What is the joint effect of tenure, price and contract?

## 🎯 Objectives

- Profile churn across segments.
- Test each suspected driver (chi-square + Cramér's V).
- Compare churned vs retained on charges (Welch t-test, Cohen's d) and tenure (Mann-Whitney).
- Fit a logistic regression and interpret odds ratios.
- Document limitations (association ≠ causation).

## ❓ Business Questions

1. What is the churn rate and revenue at risk?
2. Which categorical factor is most associated with churn?
3. Do churners pay more per month?
4. How does tenure differ?
5. What does the joint model say?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/telco_churn.csv` |
| Source | IBM Telco Customer Churn (public sample), via the Plotly datasets repository |
| URL | https://raw.githubusercontent.com/plotly/datasets/master/telco-customer-churn-by-IBM.csv |
| Rows × columns | 7,043 × 21 |
| Target | Churn (Yes/No → 1/0) |
| Quirk | `TotalCharges` contains blanks → 11 rows coerced to NaN (documented) |

## 🛠 Technologies

Python 3.13 · pandas · NumPy · SciPy (`chi2_contingency`, `ttest_ind`, `mannwhitneyu`) · statsmodels (`Logit`) · Matplotlib · Seaborn · pytest · Jupyter.

## 📁 Folder Structure

```text
17_Customer_Churn_Statistical_Analysis/
├── Dataset/raw/        # telco_churn.csv
├── src/
│   ├── data_loader.py  # types + documented TotalCharges coercion + tenure bands
│   ├── analysis.py     # KPIs, churn by segment, correlations
│   ├── stats.py        # chi-square + V, t-test + d, Mann-Whitney, logistic ORs
│   └── visualization.py
├── notebooks/churn_analysis.ipynb   (executed)
├── outputs/charts/     # 8 charts
├── outputs/processed_data/
├── outputs/reports/analysis_summary.md
├── tests/test_analysis.py   # 8 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. Validate and type the data; coerce `TotalCharges`, encode `Churn`, derive tenure bands.
2. **Association tests**: chi-square per factor, Cramér's V effect size, expected-count assumption check.
3. **Group differences**: Welch t-test on monthly charges (with Cohen's d); Mann-Whitney U on tenure (right-skewed).
4. **Correlation** of numeric features with churn (point-biserial = Pearson on 0/1).
5. **Multivariable model**: logistic regression `churn ~ tenure + MonthlyCharges + contract dummies`; odds ratios with confidence intervals and pseudo-R².
6. Charts for each result and a summary report.

---

## 📈 Key Results (verified run output)

| Metric | Value |
|---|---:|
| Customers | 7,043 |
| Churned | 1,869 (**26.54%**) |
| Monthly revenue at risk | $139,131 |
| Avg tenure | 32.4 months |
| Avg monthly charges | $64.76 |

### Chi-square driver tests
| Factor | p-value | Cramér's V |
|---|---:|---:|
| Contract | 5.9e-258 | **0.41** |
| InternetService | 9.6e-160 | 0.32 |
| PaymentMethod | 3.7e-140 | 0.30 |
| PaperlessBilling | 4.1e-58 | 0.19 |
| Dependents | 4.9e-43 | 0.16 |
| Partner | 2.1e-36 | 0.15 |
| SeniorCitizen | 1.5e-36 | 0.15 |

### Charges and tenure
- Monthly charges: churned **$74.44** vs stayed $61.27 → difference **+$13.18**, Welch t = 18.41, p = 8.6e-73, **Cohen's d = 0.47** (medium).
- Tenure: median **10 months** (churned) vs **38 months** (stayed), Mann-Whitney p = 2.4e-208.
- Correlations with churn: tenure **−0.352**, TotalCharges −0.199, MonthlyCharges +0.193, SeniorCitizen +0.151.

### Logistic regression (pseudo-R² = 0.246)
| Term | Odds ratio | p-value |
|---|---:|---:|
| tenure (per month) | **0.965** | 1.2e-68 |
| MonthlyCharges (per $) | **1.029** | 8.2e-100 |
| Month-to-month contract | **7.558** | 4.3e-34 |
| One-year contract | 2.612 | 2.7e-08 |

## 🔑 Key Findings

1. **Contract type is the strongest single driver** (V = 0.41): month-to-month customers have **7.6× the odds** of churning versus two-year contracts.
2. Churners pay **$13 more per month** on average (d = 0.47) - higher prices correlate with leaving.
3. Churners' median tenure is **10 months vs 38** - churn is a first-year phenomenon.
4. Internet service (fibre) and electronic-check payment are the next strongest factors.
5. The model explains a meaningful share of churn variation (pseudo-R² 0.246) with only four terms - and each term is highly significant.

## 💼 Business Recommendations

1. Target the first 12 months: onboarding and early-value campaigns (median churn tenure = 10m).
2. Incentivise contract upgrades: month-to-month → one-year (OR 7.6× vs 2.6×) is the biggest lever.
3. Review pricing for high-charge churners ($74 vs $61) - consider loyalty pricing.
4. Investigate fibre/electronic-check segments for service-experience issues.
5. Use the odds-ratio model for retention prioritisation, not as causal proof.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\04_Statistics_Business_Analysis\17_Customer_Churn_Statistical_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/plotly/datasets/master/telco-customer-churn-by-IBM.csv" -OutFile "Dataset\raw\telco_churn.csv"
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/churn_analysis.ipynb"
```

## 📋 Results

8 tests pass; the notebook executes end-to-end; 8 charts and a summary report are generated deterministically.

## ⚠️ Limitations

- Observational data: associations, not causal effects (contract choice correlates with unobserved commitment).
- Single telco, cross-sectional snapshot.
- Logistic model is linear in the logit and includes only four terms; pseudo-R² is not R².
- Chi-square significance grows with n; effect sizes are the meaningful guide here.
- 11 rows have missing TotalCharges.

## 🚀 Future Improvements

- Full predictive pipeline with cross-validation (Project 48).
- Survival analysis of time-to-churn.
- Segment-specific retention ROI estimates.

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
