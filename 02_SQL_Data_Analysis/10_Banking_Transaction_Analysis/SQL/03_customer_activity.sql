-- ============================================================
-- 03 · Customer and account activity
-- ============================================================

-- 3.1 Accounts by status and type
SELECT account_type, status, COUNT(*) AS accounts
FROM accounts
GROUP BY account_type, status
ORDER BY account_type, status;

-- 3.2 Customers by segment (with average account count)
SELECT c.segment,
       COUNT(DISTINCT c.customer_id) AS customers,
       COUNT(a.account_id)           AS accounts,
       ROUND(1.0 * COUNT(a.account_id) / COUNT(DISTINCT c.customer_id), 2) AS accounts_per_customer
FROM customers c
LEFT JOIN accounts a ON a.customer_id = c.customer_id
GROUP BY c.segment;

-- 3.3 Transactions per account: distribution
WITH per_account AS (
    SELECT account_id, COUNT(*) AS n
    FROM transactions
    GROUP BY account_id
)
SELECT CASE WHEN n < 100 THEN '< 100'
            WHEN n < 200 THEN '100-199'
            WHEN n < 300 THEN '200-299'
            ELSE '300+' END AS txn_band,
       COUNT(*) AS accounts
FROM per_account
GROUP BY txn_band
ORDER BY MIN(n);

-- 3.4 Top 10 customers by total turnover (3-table join)
SELECT c.customer_id, c.name, c.segment, c.city,
       COUNT(t.transaction_id)  AS txns,
       ROUND(SUM(t.amount), 2)   AS turnover
FROM customers c
JOIN accounts a     ON a.customer_id = c.customer_id
JOIN transactions t ON t.account_id = a.account_id
GROUP BY c.customer_id, c.name, c.segment, c.city
ORDER BY turnover DESC
LIMIT 10;

-- 3.5 Dormant accounts: do they transact?
SELECT a.status, COUNT(DISTINCT a.account_id) AS accounts,
       COUNT(t.transaction_id) AS txns
FROM accounts a
LEFT JOIN transactions t ON t.account_id = a.account_id
GROUP BY a.status;
