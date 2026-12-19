-- ============================================================
-- 01 · Baseline: how often do customers come back?
-- customer_id is per-order; customer_unique_id is the person.
-- ============================================================

-- 1.1 Orders per person
SELECT n_orders, COUNT(*) AS customers
FROM (
    SELECT c.customer_unique_id, COUNT(*) AS n_orders
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
GROUP BY n_orders
ORDER BY n_orders
LIMIT 10;

-- 1.2 Overall repeat rate
WITH per_customer AS (
    SELECT c.customer_unique_id, COUNT(*) AS n
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN n > 1 THEN 1 ELSE 0 END) AS repeaters,
       ROUND(100.0 * SUM(CASE WHEN n > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_pct
FROM per_customer;

-- 1.3 Days between first and second purchase (for those who returned)
WITH ranked AS (
    SELECT c.customer_unique_id, o.purchase_ts,
           ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id ORDER BY o.purchase_ts) AS rn
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
),
gaps AS (
    SELECT a.customer_unique_id,
           ROUND(julianday(b.purchase_ts) - julianday(a.purchase_ts), 0) AS days_to_second
    FROM ranked a JOIN ranked b
      ON b.customer_unique_id = a.customer_unique_id AND a.rn = 1 AND b.rn = 2
)
SELECT
    CASE WHEN days_to_second <= 30 THEN '0-30 days'
         WHEN days_to_second <= 90 THEN '31-90 days'
         WHEN days_to_second <= 180 THEN '91-180 days'
         ELSE '180+ days' END AS gap_band,
    COUNT(*) AS customers
FROM gaps
GROUP BY gap_band
ORDER BY customers DESC;
