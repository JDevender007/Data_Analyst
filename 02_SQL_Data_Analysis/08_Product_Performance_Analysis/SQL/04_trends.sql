-- ============================================================
-- 04 · Trends: which products are growing or declining?
-- Compare H1 2018 (last full half-year) with H2 2017.
-- ============================================================

-- 4.1 Monthly item revenue
SELECT strftime('%Y-%m', o.purchase_ts) AS month,
       ROUND(SUM(oi.price), 2)          AS revenue,
       COUNT(*)                        AS items
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
GROUP BY 1
ORDER BY 1;

-- 4.2 Half-over-half growth per product (products with 20+ unit in either half)
WITH half AS (
    SELECT oi.product_id,
           CASE WHEN o.purchase_ts >= '2017-07-01' AND o.purchase_ts < '2018-01-01' THEN 'h2_2017'
                WHEN o.purchase_ts >= '2018-01-01' AND o.purchase_ts < '2018-07-01' THEN 'h1_2018' END AS period,
           oi.price
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.purchase_ts >= '2017-07-01' AND o.purchase_ts < '2018-07-01'
),
agg AS (
    SELECT product_id,
           SUM(CASE WHEN period = 'h2_2017' THEN price ELSE 0 END) AS h2_2017,
           SUM(CASE WHEN period = 'h1_2018' THEN price ELSE 0 END) AS h1_2018,
           COUNT(CASE WHEN period = 'h2_2017' THEN 1 END) AS units_h2,
           COUNT(CASE WHEN period = 'h1_2018' THEN 1 END) AS units_h1
    FROM half
    GROUP BY product_id
)
SELECT a.product_id, COALESCE(p.category_en, 'unknown') AS category,
       ROUND(a.h2_2017, 2) AS h2_2017, ROUND(a.h1_2018, 2) AS h1_2018,
       ROUND(a.h1_2018 - a.h2_2017, 2) AS change
FROM agg a
LEFT JOIN products p ON p.product_id = a.product_id
WHERE a.units_h2 + a.units_h1 >= 20
ORDER BY change DESC
LIMIT 10;

-- 4.3 Biggest decliners (same filter)
WITH half AS (
    SELECT oi.product_id,
           CASE WHEN o.purchase_ts >= '2017-07-01' AND o.purchase_ts < '2018-01-01' THEN 'h2_2017'
                WHEN o.purchase_ts >= '2018-01-01' AND o.purchase_ts < '2018-07-01' THEN 'h1_2018' END AS period,
           oi.price
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.purchase_ts >= '2017-07-01' AND o.purchase_ts < '2018-07-01'
),
agg AS (
    SELECT product_id,
           SUM(CASE WHEN period = 'h2_2017' THEN price ELSE 0 END) AS h2_2017,
           SUM(CASE WHEN period = 'h1_2018' THEN price ELSE 0 END) AS h1_2018,
           COUNT(CASE WHEN period = 'h2_2017' THEN 1 END) AS units_h2,
           COUNT(CASE WHEN period = 'h1_2018' THEN 1 END) AS units_h1
    FROM half
    GROUP BY product_id
)
SELECT a.product_id, COALESCE(p.category_en, 'unknown') AS category,
       ROUND(a.h2_2017, 2) AS h2_2017, ROUND(a.h1_2018, 2) AS h1_2018,
       ROUND(a.h1_2018 - a.h2_2017, 2) AS change
FROM agg a
LEFT JOIN products p ON p.product_id = a.product_id
WHERE a.units_h2 + a.units_h1 >= 20
ORDER BY change ASC
LIMIT 10;
