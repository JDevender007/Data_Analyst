-- 03_country_and_products.sql
-- Top 10 countries by revenue, and the top 10 products (matches the Top-10 charts).
SELECT
    country,
    COUNT(DISTINCT invoice)   AS invoices,
    ROUND(SUM(revenue), 2)    AS revenue
FROM transactions
GROUP BY country
ORDER BY revenue DESC
LIMIT 10;

SELECT
    stock_code,
    any_value(description)    AS description,
    COUNT(DISTINCT invoice)   AS orders,
    SUM(quantity)             AS units,
    ROUND(SUM(revenue), 2)    AS revenue
FROM transactions
GROUP BY stock_code
ORDER BY revenue DESC
LIMIT 10;
