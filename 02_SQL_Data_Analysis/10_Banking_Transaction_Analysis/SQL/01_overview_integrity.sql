-- ============================================================
-- 01 · Overview and integrity
-- ============================================================

-- 1.1 Table inventory
SELECT 'customers' AS table_name, COUNT(*) AS rows FROM customers
UNION ALL SELECT 'accounts', COUNT(*) FROM accounts
UNION ALL SELECT 'transactions', COUNT(*) FROM transactions;

-- 1.2 Period covered
SELECT MIN(ts) AS first_txn, MAX(ts) AS last_txn, COUNT(*) AS transactions FROM transactions;

-- 1.3 Transaction type mix
SELECT txn_type, COUNT(*) AS txns, ROUND(SUM(amount), 2) AS value
FROM transactions
GROUP BY txn_type
ORDER BY txns DESC;

-- 1.4 Orphan checks (must all be 0)
SELECT 'accounts->customers' AS fk, COUNT(*) AS orphans FROM accounts a
    LEFT JOIN customers c ON c.customer_id = a.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT 'transactions->accounts', COUNT(*) FROM transactions t
    LEFT JOIN accounts a ON a.account_id = t.account_id WHERE a.account_id IS NULL;
