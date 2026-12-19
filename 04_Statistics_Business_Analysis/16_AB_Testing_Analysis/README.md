<div align="center">

# 🧪 A/B Testing Analysis

### A rigorous statistical analysis of a real mobile-game experiment (90,189 players, gate at level 30 vs 40) — hypothesis, SRM check, two-proportion z-tests, 95% confidence intervals, effect sizes, power/MDE analysis and a business recommendation.

![Python](https://img.shields.io/badge/Python-SciPy%20%C2%B7%20statsmodels%20%C2%B7%20pandas-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-8%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 16 of the 50-project portfolio, first of the Statistics category. It analyses the classic **Cookie Cats** experiment: a mobile game moved its first progression gate from level 30 to level 40 to test whether a later gate improves retention. The project demonstrates the full professional workflow: hypothesis → experiment health checks → tests with confidence intervals → effect sizes → power analysis → decision.

## 🎯 Business Hypothesis

- **H0:** 7-day retention is the same with the gate at level 30 or 40.
- **H1:** 7-day retention differs.
- **Decision rule:** reject H0 at α = 0.05, then judge practical significance from the effect size and the CI.

## 🎯 Objectives

- Check experiment health (sample ratio mismatch) before trusting any result.
- Run two-proportion z-tests for 1-day and 7-day retention with 95% CIs.
- Report effect sizes (Cohen's h) and power/MDE.
- Distinguish statistical from practical significance.
- Make an evidence-based product recommendation.

## ❓ Business Questions

1. Was the randomisation balanced?
2. Does moving the gate change 1-day retention? 7-day retention?
3. How large is the effect, and how precise?
4. Was the experiment powered to detect it?
5. Should the gate stay at 30 or move to 40?

---

## 📊 Dataset

| Property | Value |
|---|---|
| Dataset | Cookie Cats mobile game A/B test |
| Source (used) | Hugging Face: `everyinfra/mobile-games-ab-testing-retention` |
| URL | https://huggingface.co/datasets/everyinfra/mobile-games-ab-testing-retention |
| Original | Cookie Cats (Tactile Entertainment), classic public A/B dataset |
| Rows | 90,189 players |
| Columns | userid, version (gate_30/gate_40), sum_gamerounds, retention_1, retention_7 |
| Format | Parquet (converted to CSV with DuckDB) |
| License | CC BY 4.0 |

## 🛠 Technologies

Python 3.13 · pandas · NumPy · SciPy (`chisquare`, `mannwhitneyu`) · statsmodels (`proportions_ztest`, `confint_proportions_2indep`, `proportion_effectsize`, `NormalIndPower`) · Matplotlib/Seaborn · pytest · Jupyter.

## 📁 Folder Structure

```text
16_AB_Testing_Analysis/
├── Dataset/raw/        # parquet + converted CSV + schema.json
├── src/
│   ├── data_loader.py
│   ├── analysis.py
│   ├── stats.py        # SRM, z-test + CI, power, Mann-Whitney
│   └── visualization.py
├── notebooks/ab_test_analysis.ipynb   (executed)
├── outputs/charts/     # 6 charts
├── outputs/processed_data/
├── outputs/reports/analysis_summary.md
├── tests/test_analysis.py   # 8 tests
├── run_analysis.py
└── requirements.txt
```

---

## 🔬 Methodology

1. **Data validation:** exactly two groups, unique user ids, boolean metrics → 0/1.
2. **SRM check** (chi-square vs 50/50) before any outcome test.
3. **Two-proportion z-test** (two-sided) per retention metric, plus a 95% CI for the difference and Cohen's h.
4. **Power analysis:** MDE at the observed n and achieved power for the observed effect.
5. **Secondary:** game rounds (Mann-Whitney, heavy tails) and engagement bands.

---

## 📈 Key Results (verified run output)

| Check | Result |
|---|---|
| Players | 90,189 (gate_30 44,700 · gate_40 45,489) |
| **SRM** | imbalance 0.87%, χ² = 6.90, **p = 0.0086 → mismatch detected** |
| 1-day retention | 44.82% vs 44.23% → −0.59 pp, CI [−1.24, +0.06], p = 0.074 → **not significant** |
| **7-day retention** | 19.02% vs 18.20% → **−0.82 pp**, CI [−1.33, −0.31], **p = 0.0016 → significant** |
| Cohen's h (7-day) | −0.021 (small effect) |
| MDE at 80% power | ~0.74 pp (observed power for the found effect: 0.88) |
| Game rounds | mean 52.5 vs 51.3 (median 17 vs 16), Mann-Whitney p = 0.050 |
| Extreme player | user 6390605: 49,854 rounds (huge outlier) |

## 🔑 Key Findings

1. **Moving the gate to level 40 HURT 7-day retention** by 0.82 pp (−4.3% relative) with a CI that excludes zero.
2. 1-day retention also trended down (−0.59 pp) but was not significant.
3. The effect is **statistically significant but small** (h = 0.02). Practically, a 4% relative drop in 7-day retention is meaningful for a free-to-play game where retention drives revenue.
4. The experiment had 80%+ power for effects ≥ 0.74 pp, so it was adequately powered for the observed effect (0.82 pp).
5. **SRM was detected** (p = 0.0086): the split was not exactly 50/50, which is a caveat worth reporting even though the direction of the result matches the 1-day trend.
6. The 49,854-round player is a single extreme outlier that would distort any mean-based analysis.

## 💼 Business Recommendation

**Keep the gate at level 30.** The treatment (gate_40) reduced 7-day retention with a significant, adequately-powered result and a consistent negative trend on 1-day retention. Re-running with a corrected randomiser would strengthen confidence given the SRM finding, but the direction is unambiguous.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\04_Statistics_Business_Analysis\16_AB_Testing_Analysis
python -m pip install --user -r requirements.txt
```

## ▶️ Execution

```powershell
Invoke-WebRequest -Uri "https://huggingface.co/datasets/everyinfra/mobile-games-ab-testing-retention/resolve/main/data/cookie_cats.parquet" -OutFile "Dataset\raw\cookie_cats.parquet"
# convert parquet -> csv (DuckDB):
python -c "import duckdb; duckdb.connect().execute(\"COPY (SELECT * FROM 'Dataset/raw/cookie_cats.parquet') TO 'Dataset/raw/cookie_cats.csv' (HEADER)\")"
python run_analysis.py
python -m pytest tests -q
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/ab_test_analysis.ipynb"
```

## 📋 Results

8 tests pass; the notebook executes end-to-end; 6 charts and a summary report are generated deterministically.

## ⚠️ Limitations

- One experiment, one game; the finding is about this gate change only.
- SRM detected - the imbalance could bias results slightly.
- Two-sided tests only; no sequential-testing correction (a single fixed-horizon look).
- Retention is binary and coarse; revenue per player was not available.
- Association → decision here is justified by random assignment, but multiple metrics were tested (no multiplicity correction applied; the 7-day result would survive a Bonferroni correction at α = 0.025).

## 🚀 Future Improvements

- Sequential testing (always-valid p-values).
- Bayesian A/B analysis for a decision-theoretic view.
- Segment analysis (new vs returning players).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
