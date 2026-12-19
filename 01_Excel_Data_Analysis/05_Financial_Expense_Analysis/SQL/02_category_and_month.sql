-- 02_category_and_month.sql
-- Spending by category and by month (matches the category and monthly trend charts).
SELECT
    expense_category,
    COUNT(*)                       AS records,
    ROUND(SUM(amount), 2)          AS amount,
    ROUND(100.0 * SUM(amount) / SUM(SUM(amount)) OVER (), 1) AS pct_of_total
FROM expenses
GROUP BY expense_category
ORDER BY amount DESC;

SELECT
    year_month,
    COUNT(*)                       AS records,
    ROUND(SUM(amount), 2)          AS amount
FROM expenses
GROUP BY year_month
ORDER BY year_month;
