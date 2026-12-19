-- ============================================================
-- 02 · Transaction analysis: volume, value, mix over time
-- ============================================================

-- 2.1 Monthly transaction volume and value
SELECT strftime('%Y-%m', ts) AS month,
       COUNT(*)             AS txns,
       ROUND(SUM(amount), 2) AS value
FROM transactions
GROUP BY 1
ORDER BY 1;

-- 2.2 Monthly deposits vs withdrawals (conditional aggregation)
SELECT strftime('%Y-%m', ts) AS month,
       ROUND(SUM(CASE WHEN txn_type IN ('Deposit', 'Transfer In', 'Interest') THEN amount ELSE 0 END), 2) AS inflow,
       ROUND(SUM(CASE WHEN txn_type NOT IN ('Deposit', 'Transfer In', 'Interest') THEN amount ELSE 0 END), 2) AS outflow
FROM transactions
GROUP BY 1
ORDER BY 1;

-- 2.3 Channel mix
SELECT channel, COUNT(*) AS txns, ROUND(SUM(amount), 2) AS value,
       ROUND(AVG(amount), 2) AS avg_amount
FROM transactions
GROUP BY channel
ORDER BY value DESC;

-- 2.4 Transaction size profile
SELECT txn_type,
       ROUND(MIN(amount), 2) AS min,
       ROUND(AVG(amount), 2) AS avg,
       ROUND(MAX(amount), 2) AS max
FROM transactions
GROUP BY txn_type
ORDER BY avg DESC;

-- 2.5 Biggest single transactions
SELECT transaction_id, account_id, ts, txn_type, amount, counterparty
FROM transactions
ORDER BY amount DESC
LIMIT 10;
