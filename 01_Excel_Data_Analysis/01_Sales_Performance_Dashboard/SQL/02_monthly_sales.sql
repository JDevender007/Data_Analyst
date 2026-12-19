-- 02_monthly_sales.sql
-- Monthly revenue and invoice count (matches the Revenue/Invoices by Month charts).
SELECT
    strftime(invoice_date, '%Y-%m')  AS month,
    COUNT(DISTINCT invoice)         AS invoices,
    ROUND(SUM(revenue), 2)          AS revenue,
    SUM(quantity)                  AS units
FROM transactions
GROUP BY 1
ORDER BY 1;
