-- ============================================================
-- 04 · Balances: validation and statements (window functions)
-- ============================================================

-- 4.1 Balance consistency check: the delta between consecutive stored
--     balances must equal the signed transaction amount (expect 0 mismatches).
WITH deltas AS (
    SELECT account_id, transaction_id,
           balance_after - LAG(balance_after) OVER (PARTITION BY account_id
                                                    ORDER BY ts, transaction_id) AS observed_delta,
           CASE WHEN txn_type IN ('Deposit', 'Transfer In', 'Interest')
                THEN amount ELSE -amount END AS expected_delta
    FROM transactions
)
SELECT COUNT(*) AS rows_checked,
       SUM(CASE WHEN observed_delta IS NOT NULL
                 AND ABS(observed_delta - expected_delta) > 0.01 THEN 1 ELSE 0 END) AS mismatches
FROM deltas;

-- 4.2 Full account statement for account 1 (running balance recomputed)
SELECT ts, txn_type, amount, balance_after,
       ROUND(SUM(CASE WHEN txn_type IN ('Deposit', 'Transfer In', 'Interest') THEN amount ELSE -amount END)
             OVER (ORDER BY ts, transaction_id ROWS UNBOUNDED PRECEDING), 2) AS running_change
FROM transactions
WHERE account_id = 1
ORDER BY ts, transaction_id
LIMIT 25;

-- 4.3 Lowest balances ever recorded (risk of overdraft)
SELECT account_id, MIN(balance_after) AS min_balance,
       COUNT(CASE WHEN balance_after < 0 THEN 1 END) AS negative_events
FROM transactions
GROUP BY account_id
ORDER BY min_balance
LIMIT 10;

-- 4.4 Month-end balance per account (last transaction of each month)
WITH ranked AS (
    SELECT account_id, strftime('%Y-%m', ts) AS month, balance_after,
           ROW_NUMBER() OVER (PARTITION BY account_id, strftime('%Y-%m', ts)
                              ORDER BY ts DESC, transaction_id DESC) AS rn
    FROM transactions
)
SELECT month, COUNT(*) AS accounts,
       ROUND(AVG(balance_after), 2) AS avg_month_end_balance
FROM ranked
WHERE rn = 1
GROUP BY month
ORDER BY month;
