-- ============================================================
-- 06 · Reusable views
-- ============================================================

DROP VIEW IF EXISTS vw_monthly_activity;
CREATE VIEW vw_monthly_activity AS
SELECT strftime('%Y-%m', ts) AS month,
       COUNT(*)             AS txns,
       ROUND(SUM(CASE WHEN txn_type IN ('Deposit', 'Transfer In', 'Interest') THEN amount ELSE 0 END), 2) AS inflow,
       ROUND(SUM(CASE WHEN txn_type NOT IN ('Deposit', 'Transfer In', 'Interest') THEN amount ELSE 0 END), 2) AS outflow
FROM transactions
GROUP BY 1;

DROP VIEW IF EXISTS vw_account_summary;
CREATE VIEW vw_account_summary AS
SELECT a.account_id, a.account_type, a.status, c.name, c.segment,
       COUNT(t.transaction_id)      AS txns,
       ROUND(SUM(t.amount), 2)      AS turnover,
       ROUND(MIN(t.balance_after), 2) AS min_balance,
       ROUND(MAX(t.balance_after), 2) AS max_balance
FROM accounts a
JOIN customers c     ON c.customer_id = a.customer_id
LEFT JOIN transactions t ON t.account_id = a.account_id
GROUP BY a.account_id, a.account_type, a.status, c.name, c.segment;

-- Usage
SELECT * FROM vw_monthly_activity ORDER BY month LIMIT 6;
SELECT status, COUNT(*) AS accounts, ROUND(AVG(turnover), 2) AS avg_turnover
FROM vw_account_summary GROUP BY status;
