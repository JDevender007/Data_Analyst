-- ============================================================
-- 03 · Churn analysis
-- Churn definition (documented): a customer is churned when their
-- last order is more than 180 days before the dataset's last order.
-- ============================================================

-- 3.1 Overall churn rate
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
life AS (
    SELECT c.customer_unique_id, MAX(o.purchase_ts) AS last_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN julianday((SELECT max_ts FROM ref)) - julianday(last_ts) > 180 THEN 1 ELSE 0 END) AS churned,
       ROUND(100.0 * SUM(CASE WHEN julianday((SELECT max_ts FROM ref)) - julianday(last_ts) > 180 THEN 1 ELSE 0 END)
             / COUNT(*), 2) AS churn_pct
FROM life;

-- 3.2 Recency distribution (days since last order)
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
life AS (
    SELECT c.customer_unique_id,
           ROUND(julianday((SELECT max_ts FROM ref)) - julianday(MAX(o.purchase_ts)), 0) AS recency_days
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN recency_days <= 30 THEN '0-30'
            WHEN recency_days <= 90 THEN '31-90'
            WHEN recency_days <= 180 THEN '91-180'
            WHEN recency_days <= 365 THEN '181-365'
            ELSE '365+' END AS recency_band,
       COUNT(*) AS customers
FROM life
GROUP BY recency_band
ORDER BY MIN(recency_days);

-- 3.3 Churn by state (top 10 states by customers)
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
life AS (
    SELECT c.customer_unique_id, c.state, MAX(o.purchase_ts) AS last_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id, c.state
)
SELECT state, COUNT(*) AS customers,
       ROUND(100.0 * SUM(CASE WHEN julianday((SELECT max_ts FROM ref)) - julianday(last_ts) > 180 THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS churn_pct
FROM life
GROUP BY state
HAVING COUNT(*) >= 500
ORDER BY churn_pct DESC
LIMIT 10;
