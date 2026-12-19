-- ============================================================
-- 02 · Cohort retention
-- Customers grouped by the month of their FIRST purchase;
-- retention measured in months since that first purchase.
-- ============================================================

-- 2.1 Cohort sizes
WITH first_buy AS (
    SELECT c.customer_unique_id,
           MIN(strftime('%Y-%m', o.purchase_ts)) AS cohort
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT cohort, COUNT(*) AS cohort_size
FROM first_buy
GROUP BY cohort
ORDER BY cohort;

-- 2.2 Retention by months-since-first-purchase (all cohorts combined)
WITH first_buy AS (
    SELECT c.customer_unique_id,
           MIN(o.purchase_ts) AS first_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
),
later AS (
    SELECT c.customer_unique_id, o.purchase_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
)
SELECT CAST((julianday(l.purchase_ts) - julianday(f.first_ts)) / 30 AS INT) AS months_since_first,
       COUNT(DISTINCT l.customer_unique_id) AS active_customers
FROM first_buy f
JOIN later l ON l.customer_unique_id = f.customer_unique_id
WHERE l.purchase_ts > f.first_ts
GROUP BY 1
ORDER BY 1
LIMIT 13;

-- 2.3 The classic cohort matrix: cohort x month index, as a percentage
WITH first_buy AS (
    SELECT c.customer_unique_id, MIN(o.purchase_ts) AS first_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
),
act AS (
    SELECT c.customer_unique_id, o.purchase_ts
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
)
SELECT strftime('%Y-%m', f.first_ts) AS cohort,
       CAST((julianday(a.purchase_ts) - julianday(f.first_ts)) / 30 AS INT) AS month_idx,
       COUNT(DISTINCT a.customer_unique_id) AS customers
FROM first_buy f
JOIN act a ON a.customer_unique_id = f.customer_unique_id AND a.purchase_ts > f.first_ts
GROUP BY 1, 2
ORDER BY 1, 2
LIMIT 30;
