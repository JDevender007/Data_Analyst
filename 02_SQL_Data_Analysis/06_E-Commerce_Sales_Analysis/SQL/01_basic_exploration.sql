-- ============================================================
-- 01 · Basic exploration
-- Purpose: understand the shape, period and quality of the data
--         before any analysis.
-- ============================================================

-- 1.1 Table sizes (a quick inventory of the database)
SELECT 'customers'   AS table_name, COUNT(*) AS rows FROM customers
UNION ALL SELECT 'orders',      COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL SELECT 'payments',    COUNT(*) FROM payments
UNION ALL SELECT 'reviews',     COUNT(*) FROM reviews
UNION ALL SELECT 'products',    COUNT(*) FROM products;

-- 1.2 Analysis period
SELECT MIN(purchase_ts) AS first_order,
       MAX(purchase_ts) AS last_order,
       COUNT(*)          AS orders
FROM orders;

-- 1.3 Order status distribution (which orders are usable?)
SELECT order_status, COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 2) AS pct
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

-- 1.4 Data quality: missing delivery dates by status
SELECT order_status,
       COUNT(*) AS orders,
       SUM(CASE WHEN delivered_customer_ts IS NULL THEN 1 ELSE 0 END) AS missing_delivery
FROM orders
GROUP BY order_status
ORDER BY orders DESC;
