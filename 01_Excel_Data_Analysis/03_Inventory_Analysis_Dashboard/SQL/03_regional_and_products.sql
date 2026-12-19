-- 03_regional_and_products.sql
-- Region summary and top products by inventory value (matches the dashboard charts).
SELECT
    region,
    COUNT(*)                       AS records,
    ROUND(SUM(inventory_value), 2) AS inventory_value,
    SUM(units_sold)                AS units_sold,
    ROUND(AVG(stock_to_sales_ratio), 2) AS avg_stock_to_sales
FROM inventory
GROUP BY region
ORDER BY inventory_value DESC;

SELECT
    product_id,
    COUNT(*)                       AS records,
    ROUND(SUM(inventory_value), 2) AS inventory_value
FROM inventory
GROUP BY product_id
ORDER BY inventory_value DESC
LIMIT 10;
