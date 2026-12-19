-- ============================================================
-- 05 · Unusual-transaction detection (analytics, not accusations)
-- The synthetic data contains planted anomalies that are NOT labelled;
-- these queries find them by pattern.
-- ============================================================

-- 5.1 Amount z-score per account (how far each txn is from its account's norm)
-- SQLite has no STDDEV(), so it is computed as sqrt(E[x^2] - E[x]^2).
WITH scored AS (
    SELECT transaction_id, account_id, ts, txn_type, amount,
           AVG(amount) OVER (PARTITION BY account_id) AS acc_avg,
           SQRT(AVG(amount * amount) OVER (PARTITION BY account_id)
                - AVG(amount) OVER (PARTITION BY account_id) * AVG(amount) OVER (PARTITION BY account_id)) AS acc_std
    FROM transactions
)
SELECT transaction_id, account_id, ts, txn_type, amount,
       ROUND(acc_avg, 2) AS acc_avg,
       ROUND((amount - acc_avg) / NULLIF(acc_std, 0), 2) AS z_score
FROM scored
WHERE acc_std > 0
ORDER BY z_score DESC
LIMIT 10;

-- 5.2 Structuring-like pattern: repeated round cash deposits
-- ("round" = exact multiple of 1,000, the classic structuring signal)
SELECT account_id,
       COUNT(*)                AS round_cash_deposits,
       ROUND(MIN(amount), 2)    AS min_amount,
       ROUND(MAX(amount), 2)    AS max_amount,
       MIN(ts)                 AS first_ts,
       MAX(ts)                 AS last_ts
FROM transactions
WHERE txn_type = 'Deposit'
  AND channel = 'Branch'
  AND amount >= 10000
  AND amount % 1000 = 0
GROUP BY account_id
HAVING COUNT(*) >= 3
ORDER BY round_cash_deposits DESC;

-- 5.3 Sudden large inflow followed by rapid outflows (same account)
WITH big_in AS (
    SELECT transaction_id, account_id, ts, amount
    FROM transactions
    WHERE txn_type = 'Transfer In' AND amount >= 500000
),
follow_ups AS (
    SELECT b.account_id, b.ts AS inflow_ts, b.amount AS inflow,
           COUNT(t.transaction_id) AS outflows,
           ROUND(SUM(t.amount), 2)  AS outflow_value
    FROM big_in b
    JOIN transactions t
      ON t.account_id = b.account_id
     AND t.ts > b.ts
     AND t.ts <= datetime(b.ts, '+2 days')
     AND t.txn_type = 'Transfer Out'
    GROUP BY b.account_id, b.ts, b.amount
)
SELECT * FROM follow_ups ORDER BY inflow DESC;

-- 5.4 Velocity: accounts with the most transactions in a single day
SELECT account_id, date(ts) AS day, COUNT(*) AS txns
FROM transactions
GROUP BY account_id, date(ts)
ORDER BY txns DESC
LIMIT 10;

-- 5.5 Flagged-account summary (union of the patterns above)
WITH round_cash AS (
    SELECT account_id FROM transactions
    WHERE txn_type = 'Deposit' AND channel = 'Branch' AND amount >= 10000 AND amount % 1000 = 0
    GROUP BY account_id HAVING COUNT(*) >= 3
),
big_flow AS (
    SELECT DISTINCT account_id FROM transactions
    WHERE txn_type = 'Transfer In' AND amount >= 500000
)
SELECT a.account_id, c.name, a.status,
       CASE WHEN a.account_id IN (SELECT account_id FROM round_cash) THEN 'round cash deposits' ELSE '' END AS pattern_1,
       CASE WHEN a.account_id IN (SELECT account_id FROM big_flow) THEN 'large rapid flow' ELSE '' END AS pattern_2
FROM accounts a
JOIN customers c ON c.customer_id = a.customer_id
WHERE a.account_id IN (SELECT account_id FROM round_cash)
   OR a.account_id IN (SELECT account_id FROM big_flow)
ORDER BY a.account_id;
