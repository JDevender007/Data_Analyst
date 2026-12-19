-- 02_abc_classification.sql
-- Independent ABC classification by revenue (80% / 95% cumulative cut-offs)
-- using window functions, to be compared with the Python inventory master.
WITH sku_rev AS (
    SELECT stock_code, SUM(revenue) AS revenue
    FROM transactions
    GROUP BY stock_code
), ranked AS (
    SELECT
        stock_code,
        revenue,
        SUM(revenue) OVER (ORDER BY revenue DESC
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(revenue) OVER () AS cum_share
    FROM sku_rev
)
SELECT
    CASE WHEN cum_share <= 0.80 THEN 'A'
         WHEN cum_share <= 0.95 THEN 'B'
         ELSE 'C' END AS abc,
    COUNT(*)                  AS skus,
    ROUND(SUM(revenue), 2)    AS revenue
FROM ranked
GROUP BY 1
ORDER BY 1;
