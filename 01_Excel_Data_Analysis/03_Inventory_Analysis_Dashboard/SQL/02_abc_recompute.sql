-- 02_abc_recompute.sql
-- Recompute the ABC classification of products by inventory value with window
-- functions. Expected product counts: A = 320, B = 110, C = 70.
WITH prod AS (
    SELECT product_id, SUM(inventory_value) AS value
    FROM inventory
    GROUP BY product_id
), ranked AS (
    SELECT
        product_id,
        value,
        SUM(value) OVER (ORDER BY value DESC
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(value) OVER () AS cum_share
    FROM prod
)
SELECT
    CASE WHEN cum_share <= 0.80 THEN 'A'
         WHEN cum_share <= 0.95 THEN 'B'
         ELSE 'C' END AS abc,
    COUNT(*)              AS products,
    ROUND(SUM(value), 2)  AS inventory_value
FROM ranked
GROUP BY 1
ORDER BY 1;
