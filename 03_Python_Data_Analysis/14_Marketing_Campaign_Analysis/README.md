<div align="center">

# 📣 Marketing Campaign Analysis

### A statistical Python analysis of 41,188 bank telemarketing contacts (4,640 subscriptions, 11.27% conversion) — channel effectiveness, previous-outcome lift, campaign effort, monthly patterns and chi-square factor testing with SciPy.

![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20SciPy%20%C2%B7%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-7%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 14 of the 50-project portfolio (Python category). It analyses a real bank marketing campaign (UCI Bank Marketing, 41,188 contacts) and answers the questions a marketing analyst asks: which channel converts, does history predict subscription, does repeated contacting help, and which factors are statistically associated with conversion - with effect sizes, not just p-values.

## 🎯 Business Problem

- Which contact channel (cellular vs telephone) should the campaign use?
- Is it worth contacting people who responded in earlier campaigns?
- Does contacting someone more often increase conversion?
- Which customer factors are statistically related to subscribing?

## 🎯 Objectives

- Quantify the campaign funnel and conversion rate.
- Compare channels, previous outcomes, contact effort, months, jobs.
- Run hypothesis tests (chi-square, Welch t-test) with effect sizes.
- Document what the data cannot support (CTR, CAC, ROI: no impressions/costs in the data).
- Deliver tested code, charts and a report.

## ❓ Business Questions

1. What is the overall conversion rate?
2. Which channel converts better?
3. How much does a previous successful outcome lift conversion?
4. Does more contacting help?
5. Which factors are significantly associated with subscription?
6. Do converted calls last longer?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/bank-additional-full.csv` |
| Source | UCI Machine Learning Repository, ID 222 (Bank Marketing) |
| URL | https://archive.ics.uci.edu/dataset/222/bank+marketing |
| Records | 41,188 × 21 |
| Missing values | 0 |
| Period | Portuguese bank phone campaign (2008–2010 data; May–Nov months present) |
| Target | `y` = subscribed a term deposit (yes/no → `subscribed` 0/1) |
| License | CC BY 4.0 (UCI) |

Columns: age, job, marital, education, default, housing, loan, contact, month, day_of_week, duration, campaign, pdays, previous, poutcome, emp.var.rate, cons.price.idx, cons.conf.idx, euribor3m, nr.employed, y.

## 🛠 Technologies

Python 3.13 · pandas · NumPy · SciPy (`stats.chi2_contingency`, `ttest_ind`) · Matplotlib · Seaborn · pytest · nbformat/nbconvert.

## 📁 Folder Structure

```text
14_Marketing_Campaign_Analysis/
├── Dataset/raw/            # campaign CSV (committed)
├── src/
│   ├── data_loader.py      # schema validation + derived subscribed / campaign_band / duration_min
│   ├── analysis.py         # funnel, conversion by factor, monthly, effort, duration
│   ├── stats.py            # chi-square + Cramer's V, Welch t-test with Cohen's d
│   └── visualization.py    # 8 charts
├── notebooks/marketing_campaign_analysis.ipynb   (executed)
├── outputs/
│   ├── charts/             # 8 PNGs
│   ├── processed_data/     # tables + tests.csv
│   └── reports/analysis_summary.md
├── tests/test_analysis.py  # 7 tests
├── run_analysis.py
├── requirements.txt
├── Documentation/
└── README.md
```

---

## 🔬 Analysis Methodology

1. Validate the schema, build `subscribed` (binary target), `campaign_band` and `duration_min`.
2. **Descriptive**: funnel, conversion by channel / previous outcome / month / effort / job (min 100 contacts).
3. **Inferential** (SciPy):
   - Chi-square test of independence per factor, with **Cramér's V** effect size and a check of the expected-count assumption (≥ 5).
   - **Welch t-test** on call duration (converted vs not) with Cohen's d - explicitly *descriptive*, because duration is only known after the call (UCI caveat).
4. Charts, processed tables and a summary report.

---

## 📈 Key Results (verified run output)

| Metric | Value |
|---|---:|
| Contacts | 41,188 |
| Subscriptions | 4,640 |
| **Conversion rate** | **11.27%** |
| Avg contacts per customer | 2.57 |
| Median call length | 3.0 min |

### Channel
| Channel | Contacts | Converted | Conversion |
|---|---:|---:|---:|
| cellular | 26,144 | 3,853 | **14.74%** |
| telephone | 15,044 | 787 | **5.23%** |

### Previous campaign outcome
| Outcome | Customers | Conversion |
|---|---:|---:|
| success | 1,373 | **65.11%** |
| failure | 4,252 | 14.23% |
| nonexistent | 35,563 | 8.83% |

### Chi-square tests (target: subscription)
| Factor | chi² | p-value | Significant | Cramér's V |
|---|---:|---:|---|---:|
| poutcome | 4,230.5 | < 1e-300 | yes | **0.32** |
| month | 3,101.1 | < 1e-300 | yes | 0.274 |
| job | 961.2 | 4e-199 | yes | 0.153 |
| contact | 862.3 | 2e-189 | yes | 0.145 |
| campaign_band | 202.2 | 1e-43 | yes | 0.07 |
| housing | 5.7 | 0.058 | **no** | 0.012 |
| loan | 1.1 | 0.579 | **no** | 0.005 |

### Call duration (descriptive)
Converted calls average **9.22 min** vs **3.68 min** (difference 5.54, Welch t = 55.5, p ≈ 0, Cohen's d = 1.04 - a large effect).

## 🔑 Key Findings

1. Cellular converts **2.8×** better than telephone (14.7% vs 5.2%).
2. A previous **success** is the strongest signal: **65.1%** conversion vs 8.8% for cold contacts (V = 0.32).
3. **More contacts do not help** - conversion falls with each extra contact band (V = 0.07).
4. Month matters (V = 0.27) - seasonality/economic timing.
5. Housing/loan ownership are **not** associated with subscription (p > 0.05).
6. Converted calls are much longer, but duration is a *result*, not a targeting tool.

## 💼 Business Recommendations

1. Prioritise cellular over telephone contacts.
2. Re-target previous campaign successes first - they convert at 65%.
3. Cap retries: extra contacts correlate with lower conversion.
4. Focus on the best-performing months/jobs rather than blanket calling.
5. Do not exclude customers by housing/loan status - those factors are not significant.
6. Add costs per contact to enable real ROI/CAC analysis (not possible in this dataset).

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\03_Python_Data_Analysis\14_Marketing_Campaign_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/marketing_campaign_analysis.ipynb"
```

## 📋 Results

7 tests pass; the notebook executes end-to-end; 8 charts and 6 tables plus the tests table are written deterministically.

## ⚠️ Limitations

- No impressions, clicks, costs or returns in the data: **CTR, CAC and ROI cannot be computed** and are not reported.
- Data from one Portuguese bank (2008–2010), not a current market.
- Chi-square shows association, not causation.
- Call duration is known only after the call (UCI explicitly warns against using it for prediction).
- `campaign_band` has many rows per band but conversion differences are small.

## 🚀 Future Improvements

- Train a propensity model (Project 48 shows the ML workflow) with duration excluded.
- Add uplift modelling if a control group becomes available.
- Power BI marketing dashboard (Project 25).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
