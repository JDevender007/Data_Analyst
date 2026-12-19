-- 03_dead_stock.sql
-- SKUs with no sales in the last 180 days of the period (expected dead_stock = 1,365).
WITH last_sale AS (
    SELECT stock_code, MAX(invoice_date) AS last_sale
    FROM transactions
    GROUP BY stock_code
), period_end AS (
    SELECT MAX(invoice_date) AS period_end FROM transactions
)
SELECT
    COUNT(*) AS skus,
    SUM(CASE WHEN date_diff('day', last_sale, period_end) > 180 THEN 1 ELSE 0 END) AS dead_stock_skus
FROM last_sale, period_end;
