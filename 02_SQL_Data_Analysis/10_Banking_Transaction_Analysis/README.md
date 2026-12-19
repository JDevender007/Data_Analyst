<div align="center">

# 🏦 Banking Transaction Analysis

### A SQL analytics project on a 68,430-transaction banking database (400 accounts, 300 customers) — transaction trends, customer activity, balance validation with window functions, and pattern-based unusual-transaction detection.

![SQL](https://img.shields.io/badge/SQL-SQLite%20%7C%20PostgreSQL%20%7C%20SQL%20Server-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📖 Overview

Project 10 of the 50-project portfolio, completing the SQL category. It builds a normalized banking database and analyses it like a bank analytics team would: monthly flows, channel mix, account/customer activity, balance integrity, and anomaly-pattern detection (round cash deposits, sudden large flows, velocity, z-scores).

> **Data note (honest labelling):** the data is **synthetic**, generated with a **fixed seed (7)** by `Scripts/01_generate_and_build.py`. Real banking transactions are personal financial information and are not used. The generator plants a few anomalous behaviours **without labelling them**, so the detection SQL has to find them on its own.

## 🎯 Business Problem

A bank's transaction table is huge but answers nothing by itself:

- How do inflow/outflow and channels evolve?
- Which customers/accounts matter, and which are dormant?
- Are stored balances trustworthy?
- Which accounts show unusual patterns worth investigation?

## 🎯 Objectives

- Design a 3-table banking schema with constraints and indexes.
- Answer transaction, customer and balance questions in SQL.
- Validate stored balances with window functions.
- Detect unusual patterns without hard-coding account ids.
- Document findings responsibly (analytics, not accusations).

## ❓ Business Questions

1. What is the transaction mix and monthly flow trend?
2. Which channels carry the most value?
3. How active are accounts and customers?
4. Do stored balances reconcile with the transactions?
5. Which accounts show structuring-like or high-velocity patterns?

---

## 📊 Dataset

Synthetic, seed 7 (reproducible).

| Table | Rows |
|---|---:|
| customers | 300 |
| accounts | 400 |
| transactions | 68,430 |

Fields: customers(id, name, city, segment, birth_year) · accounts(id, customer_id, type, opened_date, status) · transactions(id, account_id, ts, type, amount, channel, counterparty, balance_after).

Planted (unlabelled) anomalies: 3 accounts with six round ₹49,000 branch cash deposits; 1 account with a ₹1.5M transfer-in followed by 3 × ₹480,000 transfer-outs within hours.

## 🛠 Technologies

SQLite · SQL (joins, CTEs, window functions: LAG, ROW_NUMBER, running sums, partitioned averages) · Python generator/runner. Portable to PostgreSQL / SQL Server (notes in the data dictionary).

## 📁 Folder Structure

```text
10_Banking_Transaction_Analysis/
├── Dataset/          # generated CSVs
├── Database/         # schema.sql + bank.db
├── SQL/
│   ├── 01_overview_integrity.sql
│   ├── 02_transaction_analysis.sql
│   ├── 03_customer_activity.sql
│   ├── 04_balances.sql
│   ├── 05_anomaly_detection.sql
│   └── 06_views.sql
├── Scripts/          # 01_generate_and_build.py, 02_run_queries.py
├── Documentation/    # data_dictionary.md
├── Reports/          # Banking_Analysis_Insights.md
└── README.md
```

---

## 🔬 Methodology

1. Generate reproducible data with realistic behaviour plus hidden anomalies; recompute `balance_after` chronologically.
2. Load via schema with PK/FK/CHECK constraints and indexes.
3. Analyse flows, channels, activity and balances.
4. Detect anomalies with SQL patterns (z-score, round amounts, velocity, inflow→outflow sequences).
5. Summarise flagged accounts in one query.

---

## 📈 Key Results (verified query output)

| Analysis | Result |
|---|---|
| Integrity | 0 orphans |
| Transaction mix | Deposit 8,898 · Payment 26,910 · Withdrawal 15,947 · Transfer Out 10,754 · Interest/Fee 2,960 each |
| Channels | ATM / Online / Branch / UPI (see output) |
| Accounts | 370 Active, 30 Dormant |
| Balance validation | **68,430 rows checked, 0 mismatches** |
| Z-score top | account 177, ₹1,500,000 transfer-in, **z = 11.69** |
| Round-cash pattern | accounts **186, 249, 275** (6 × ₹49,000 each) |
| Large rapid flow | account **177** (₹1.5M in → 3 × ₹480k out) |
| Velocity max | 5 transactions per account-day |

All four planted anomaly accounts were found by the queries: 177, 186, 249, 275.

## 🔑 Key Findings

1. Stored balances are trustworthy: every one of 68,430 rows reconciles with the signed transaction stream.
2. Deposits dominate value (₹510M), payments dominate count (26,910).
3. 7.5% of accounts are dormant and hold no transactions.
4. The anomaly queries isolate exactly the four planted accounts with no hard-coded ids - patterns, not lists.
5. Segment sizes are balanced (211 Retail, 49 Premium, 40 Business customers).

## 💼 Business Recommendations

1. Add the flagged-account query to a monthly compliance review.
2. Investigate dormant accounts for closure or reactivation.
3. Keep balance-reconciliation SQL as a standing data-quality test.
4. Extend the z-score approach with peer-group (segment) baselines.
5. Alert on inflow→outflow bursts within 48 hours.

## ⚙️ Installation

```powershell
cd D:\Projects\Data_Analyst\02_SQL_Data_Analysis\10_Banking_Transaction_Analysis
# Python 3.10+ with pandas
```

## ▶️ Execution

```powershell
python Scripts\01_generate_and_build.py
python Scripts\02_run_queries.py
```

## 📋 Results

All 6 SQL files run cleanly. The planted anomalies were recovered purely by pattern SQL, and the balance check passes 100%.

## ⚠️ Limitations

- Synthetic data: patterns are realistic but the customers aren't real.
- SQLite lacks STDDEV (computed via sqrt(E[x²]−E[x]²) - documented); MySQL/PostgreSQL have STDDEV built in.
- Z-scores assume approximate normality per account; peer-group baselines would be more robust.
- Rule-based detection is a starting point for investigation, not proof.

## 🚀 Future Improvements

- Port to PostgreSQL with stored procedures for the flagging pipeline.
- Add peer-group anomaly baselines.
- Build a Power BI fraud-monitoring view (Project 24).

---

## 👨‍💻 Author

**Devender J** — Data Analyst • Python Developer • AI & ML Enthusiast
<a href="https://github.com/JDevender007"><img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/></a>
<a href="https://www.linkedin.com/in/devender-j"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white"/></a>
