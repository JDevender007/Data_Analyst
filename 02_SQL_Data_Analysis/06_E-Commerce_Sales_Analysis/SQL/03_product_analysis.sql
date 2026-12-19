-- ============================================================
-- 03 · Product analysis
-- Business question: which categories and products earn, and
--                    how concentrated is the catalogue?
-- ============================================================

-- 3.1 Category performance (item revenue)
SELECT COALESCE(p.category_en, 'unknown')   AS category,
       COUNT(*)                             AS items_sold,
       ROUND(SUM(oi.price), 2)              AS revenue,
       ROUND(AVG(oi.price), 2)              AS avg_item_price
FROM order_items oi
LEFT JOIN products p ON p.product_id = oi.product_id
GROUP BY 1
ORDER BY revenue DESC
LIMIT 15;

-- 3.2 Revenue share of the top categories
WITH cat AS (
    SELECT COALESCE(p.category_en, 'unknown') AS category, SUM(oi.price) AS revenue
    FROM order_items oi
    LEFT JOIN products p ON p.product_id = oi.product_id
    GROUP BY 1
)
SELECT category, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS pct_of_total
FROM cat
ORDER BY revenue DESC
LIMIT 10;

-- 3.3 Top 10 products by revenue
SELECT oi.product_id, COALESCE(p.category_en, 'unknown') AS category,
       COUNT(*)               AS units,
       ROUND(SUM(oi.price), 2) AS revenue
FROM order_items oi
LEFT JOIN products p ON p.product_id = oi.product_id
GROUP BY oi.product_id, category
ORDER BY revenue DESC
LIMIT 10;

-- 3.4 Products never sold (catalogue dead weight)
SELECT COUNT(*) AS unsold_products
FROM products p
WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.product_id = p.product_id);
