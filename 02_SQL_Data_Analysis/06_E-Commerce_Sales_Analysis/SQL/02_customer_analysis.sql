-- ============================================================
-- 02 · Customer analysis
-- Business question: who buys, and do they come back?
-- Note: customer_id is per-order; customer_unique_id identifies
--       the person. Repeat analysis must use the unique id.
-- ============================================================

-- 2.1 Orders per person: how many customers bought more than once?
SELECT orders_per_customer, COUNT(*) AS customers
FROM (
    SELECT c.customer_unique_id, COUNT(*) AS orders_per_customer
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
GROUP BY orders_per_customer
ORDER BY orders_per_customer
LIMIT 12;

-- 2.2 Repeat-purchase rate
WITH per_customer AS (
    SELECT c.customer_unique_id, COUNT(*) AS n_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*)                                                    AS customers,
       SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END)               AS repeat_customers,
       ROUND(100.0 * SUM(CASE WHEN n_orders > 1 THEN 1 ELSE 0 END)
             / COUNT(*), 2)                                        AS repeat_rate_pct
FROM per_customer;

-- 2.3 Customer geography
SELECT c.state, COUNT(DISTINCT c.customer_unique_id) AS customers,
       COUNT(*) AS orders
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.state
ORDER BY orders DESC
LIMIT 10;

-- 2.4 Top customers by total paid
SELECT c.customer_unique_id, c.state,
       ROUND(SUM(p.payment_value), 2) AS total_paid,
       COUNT(DISTINCT o.order_id)    AS orders
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN payments p  ON p.order_id = o.order_id
GROUP BY c.customer_unique_id, c.state
ORDER BY total_paid DESC
LIMIT 10;
