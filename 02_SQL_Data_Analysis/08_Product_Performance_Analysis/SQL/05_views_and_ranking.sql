-- ============================================================
-- 05 · Reusable views and ranking
-- ============================================================

DROP VIEW IF EXISTS vw_product_performance;
CREATE VIEW vw_product_performance AS
SELECT oi.product_id,
       COALESCE(p.category_en, 'unknown') AS category,
       COUNT(*)            AS units,
       ROUND(SUM(oi.price), 2) AS revenue,
       ROUND(AVG(oi.price), 2) AS avg_price,
       MIN(o.purchase_ts)  AS first_sale,
       MAX(o.purchase_ts)  AS last_sale
FROM order_items oi
JOIN orders o         ON o.order_id = oi.order_id
LEFT JOIN products p  ON p.product_id = oi.product_id
GROUP BY oi.product_id, category;

DROP VIEW IF EXISTS vw_category_performance;
CREATE VIEW vw_category_performance AS
SELECT category,
       COUNT(*)                   AS products,
       SUM(units)                 AS units,
       ROUND(SUM(revenue), 2)     AS revenue,
       ROUND(SUM(revenue) / SUM(units), 2) AS revenue_per_unit
FROM vw_product_performance
GROUP BY category;

-- Top 3 products per category (ROW_NUMBER on the view)
WITH ranked AS (
    SELECT category, product_id, revenue,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM vw_product_performance
)
SELECT category, product_id, revenue, rn
FROM ranked
WHERE rn = 1
ORDER BY revenue DESC
LIMIT 10;

-- Category summary from the view
SELECT * FROM vw_category_performance ORDER BY revenue DESC LIMIT 5;
