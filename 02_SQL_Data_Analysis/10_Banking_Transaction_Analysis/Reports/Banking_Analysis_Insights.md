# Banking Analysis Insights

**Project:** 10_Banking_Transaction_Analysis · **Data:** synthetic banking database (seed 7)
**Scale:** 300 customers · 400 accounts · 68,430 transactions (2023-01 → 2024-12)
**Tools:** SQLite SQL (CTEs, window functions) · Python generator/runner

---

## 1. Executive summary

The transaction ledger is internally consistent - all 68,430 stored balances reconcile with the signed transaction stream - and the pattern-based detection queries independently recover all four deliberately planted anomaly accounts (three with repeated ₹49,000 cash deposits, one with a ₹1.5M inflow followed by three ₹480k outflows). Deposits carry most of the value (₹510M) while payments dominate the count (26,910). 30 of 400 accounts are dormant.

## 2. Method

Generate reproducible data with hidden anomalies → load with constraints → analyse flows/channels/activity → validate balances with window functions → detect patterns → summarise.

## 3. Findings

### 3.1 Transaction mix
| Type | Txns | Value (₹) |
|---|---:|---:|
| Payment | 26,910 | 164,593,299 |
| Withdrawal | 15,947 | 96,873,583 |
| Transfer Out | 10,754 | 66,913,288 |
| Deposit | 8,898 | 510,342,647 |
| Interest | 2,960 | 6,021,876 |
| Fee | 2,960 | 223,125 |
| Transfer In | 1 | 1,500,000 |

### 3.2 Accounts and customers
- 370 Active / 30 Dormant accounts (253 Savings active, 117 Current active).
- Segments: Retail 211 customers, Premium 49, Business 40 (≈1.3–1.4 accounts each).
- Transaction volume per account: 346 accounts in the 100–199 band, 24 in 200–299.

### 3.3 Balance integrity
- Rows checked: 68,430 · **mismatches: 0**.
- Lowest recorded balances and month-end balance profiles available in `04_balances.sql`.

### 3.4 Anomaly detection
| Account | Pattern | Evidence |
|---:|---|---|
| 177 | large rapid flow | ₹1.5M Transfer In (z = 11.69), then 3 × ₹480k Transfer Out |
| 186 | round cash deposits | 6 × ₹49,000, 2024-06-03 → 06-17 |
| 249 | round cash deposits | 6 × ₹49,000, 2024-06-01 → 06-16 |
| 275 | round cash deposits | 6 × ₹49,000, 2024-06-01 → 06-17 |

The generator logged these account ids as planted; the SQL found the same set without using that list.

## 4. Recommendations

| # | Recommendation | Evidence |
|---|---|---|
| 1 | Monthly compliance review of flagged accounts | 4 accounts flagged by pattern |
| 2 | Close or reactivate dormant accounts | 30 dormant, 0 txns |
| 3 | Keep the balance-reconciliation test in CI | 0 mismatches today |
| 4 | Peer-group z-scores by segment | single-account baselines are noisy |
| 5 | 48-hour inflow→outflow alerts | account 177 pattern |

## 5. Limitations

- Synthetic data.
- Rule thresholds (10k, 1k multiples, 500k) are policy choices.
- Z-scores assume rough normality; small accounts inflate them.
- Detection is a screening tool, not proof of wrongdoing.

## 6. Reproducibility

```powershell
python Scripts\01_generate_and_build.py
python Scripts\02_run_queries.py
```
