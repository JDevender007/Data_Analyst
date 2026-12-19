-- ============================================================
-- 06 · Reusable customer-lifecycle view
-- ============================================================

DROP VIEW IF EXISTS vw_customer_lifecycle;
CREATE VIEW vw_customer_lifecycle AS
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
life AS (
    SELECT c.customer_unique_id,
           c.state,
           MIN(o.purchase_ts) AS first_ts,
           MAX(o.purchase_ts) AS last_ts,
           COUNT(DISTINCT o.order_id) AS orders
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id, c.state
),
monetary AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS lifetime_value
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
)
SELECT l.customer_unique_id, l.state, l.first_ts, l.last_ts, l.orders,
       ROUND(m.lifetime_value, 2) AS lifetime_value,
       ROUND(julianday((SELECT max_ts FROM ref)) - julianday(l.last_ts), 0) AS recency_days,
       CASE WHEN julianday((SELECT max_ts FROM ref)) - julianday(l.last_ts) > 180 THEN 1 ELSE 0 END AS churned
FROM life l JOIN monetary m ON m.customer_unique_id = l.customer_unique_id;

-- usage example
SELECT churned, COUNT(*) AS customers, ROUND(AVG(lifetime_value), 2) AS avg_ltv
FROM vw_customer_lifecycle
GROUP BY churned;
