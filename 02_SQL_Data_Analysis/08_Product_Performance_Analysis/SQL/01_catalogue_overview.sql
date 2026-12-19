-- ============================================================
-- 01 · Catalogue overview
-- ============================================================

-- 1.1 Catalogue size and category breadth
SELECT COUNT(*) AS products,
       COUNT(DISTINCT category_en) AS categories,
       SUM(CASE WHEN category_en IS NULL THEN 1 ELSE 0 END) AS uncategorized
FROM products;

-- 1.2 How many products ever sold?
SELECT COUNT(*) AS products,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM order_items oi WHERE oi.product_id = p.product_id) THEN 1 ELSE 0 END) AS sold,
       SUM(CASE WHEN NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.product_id = p.product_id) THEN 1 ELSE 0 END) AS never_sold
FROM products p;

-- 1.3 Price statistics per item
SELECT COUNT(*)                    AS items,
       ROUND(MIN(price), 2)         AS min_price,
       ROUND(AVG(price), 2)         AS avg_price,
       ROUND(MAX(price), 2)         AS max_price,
       ROUND(SUM(price), 2)         AS revenue
FROM order_items;

-- 1.4 Data quality: items pointing at missing products
SELECT COUNT(*) AS items_without_product
FROM order_items oi
LEFT JOIN products p ON p.product_id = oi.product_id
WHERE p.product_id IS NULL;
