-- ============================================================
-- 02 · Product revenue and concentration
-- ============================================================

-- 2.1 Top 10 products by revenue
SELECT oi.product_id,
       COALESCE(p.category_en, 'unknown') AS category,
       COUNT(*)                       AS units,
       ROUND(SUM(oi.price), 2)        AS revenue,
       ROUND(AVG(oi.price), 2)        AS avg_price
FROM order_items oi
LEFT JOIN products p ON p.product_id = oi.product_id
GROUP BY oi.product_id, category
ORDER BY revenue DESC
LIMIT 10;

-- 2.2 Pareto: how many products make 80% / 95% of revenue?
WITH prod AS (
    SELECT product_id, SUM(price) AS revenue
    FROM order_items
    GROUP BY product_id
),
ranked AS (
    SELECT product_id, revenue,
           ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn,
           SUM(revenue) OVER (ORDER BY revenue DESC
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
               / SUM(revenue) OVER () AS cum_share
    FROM prod
)
SELECT MIN(CASE WHEN cum_share >= 0.80 THEN rn END) AS products_for_80pct,
       MIN(CASE WHEN cum_share >= 0.95 THEN rn END) AS products_for_95pct,
       COUNT(*)                                    AS products_with_sales
FROM ranked;

-- 2.3 Price vs volume: are cheap products the volume drivers?
WITH prod AS (
    SELECT product_id, SUM(price) AS revenue, COUNT(*) AS units, AVG(price) AS avg_price
    FROM order_items
    GROUP BY product_id
)
SELECT CASE WHEN avg_price < 50  THEN '< 50'
            WHEN avg_price < 100 THEN '50-100'
            WHEN avg_price < 200 THEN '100-200'
            ELSE '200+' END AS price_band,
       COUNT(*)                   AS products,
       SUM(units)                 AS units,
       ROUND(SUM(revenue), 2)     AS revenue
FROM prod
GROUP BY price_band
ORDER BY MIN(avg_price);
