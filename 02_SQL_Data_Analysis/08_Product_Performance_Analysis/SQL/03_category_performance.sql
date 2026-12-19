-- ============================================================
-- 03 · Category performance
-- ============================================================

-- 3.1 Category ranking by revenue (with window-function rank and share)
WITH cat AS (
    SELECT COALESCE(p.category_en, 'unknown') AS category,
           COUNT(*)          AS units,
           SUM(oi.price)     AS revenue,
           AVG(oi.price)     AS avg_price
    FROM order_items oi
    LEFT JOIN products p ON p.product_id = oi.product_id
    GROUP BY 1
)
SELECT RANK() OVER (ORDER BY revenue DESC)                     AS rnk,
       category,
       units,
       ROUND(revenue, 2)                                       AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)         AS pct_of_total,
       ROUND(avg_price, 2)                                     AS avg_item_price
FROM cat
ORDER BY rnk
LIMIT 20;

-- 3.2 Cumulative category share (how many categories for 80%?)
WITH cat AS (
    SELECT COALESCE(p.category_en, 'unknown') AS category, SUM(oi.price) AS revenue
    FROM order_items oi
    LEFT JOIN products p ON p.product_id = oi.product_id
    GROUP BY 1
),
ranked AS (
    SELECT category, revenue,
           SUM(revenue) OVER (ORDER BY revenue DESC
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
               / SUM(revenue) OVER () AS cum_share
    FROM cat
)
SELECT MIN(CASE WHEN cum_share >= 0.80 THEN category END) AS category_at_80pct,
       COUNT(*)                                            AS categories
FROM ranked;

-- 3.3 Category breadth: products per category vs revenue per category
SELECT COALESCE(p.category_en, 'unknown') AS category,
       COUNT(DISTINCT p.product_id)       AS products,
       ROUND(SUM(oi.price), 2)            AS revenue,
       ROUND(SUM(oi.price) / COUNT(DISTINCT p.product_id), 2) AS revenue_per_product
FROM order_items oi
LEFT JOIN products p ON p.product_id = oi.product_id
GROUP BY 1
ORDER BY revenue_per_product DESC
LIMIT 10;
