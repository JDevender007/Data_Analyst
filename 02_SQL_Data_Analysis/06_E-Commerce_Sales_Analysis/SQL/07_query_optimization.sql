-- ============================================================
-- 07 · Query optimization
-- Demonstrates how indexes change the plan, and how a function
-- on a column defeats an index.
-- ============================================================

-- 7.1 Plan for a join filtered by state (idx_customers_state exists)
EXPLAIN QUERY PLAN
SELECT COUNT(*) FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE c.state = 'SP';

-- 7.2 Same query but wrapping the indexed column in a function:
--     the index can no longer be used (full scan).
EXPLAIN QUERY PLAN
SELECT COUNT(*) FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE LOWER(c.state) = 'sp';

-- 7.3 Rewrite 7.2 to stay index-friendly
EXPLAIN QUERY PLAN
SELECT COUNT(*) FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE c.state = UPPER('sp');

-- 7.4 Month filtering: strftime() on the column prevents index use,
--     a range on the raw timestamp uses idx_orders_purchase.
EXPLAIN QUERY PLAN
SELECT COUNT(*) FROM orders WHERE strftime('%Y-%m', purchase_ts) = '2018-01';

EXPLAIN QUERY PLAN
SELECT COUNT(*) FROM orders
WHERE purchase_ts >= '2018-01-01' AND purchase_ts < '2018-02-01';
