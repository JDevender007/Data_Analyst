-- 01_kpi_reconciliation.sql
-- Headline KPIs for the Excel dashboard, recomputed from the cleaned transactions.
-- Expected: revenue = 19,675,940.59 | invoices = 39,568 | units = 11,188,234 | countries = 43
SELECT
    COUNT(DISTINCT invoice)                AS invoices,
    ROUND(SUM(revenue), 2)                 AS total_revenue_gbp,
    SUM(quantity)                         AS total_units,
    COUNT(DISTINCT country)               AS countries,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice), 2) AS avg_order_value
FROM transactions;

-- Largest single invoice (expected 168,469.60)
SELECT invoice, ROUND(SUM(revenue), 2) AS invoice_value
FROM transactions
GROUP BY invoice
ORDER BY invoice_value DESC
LIMIT 1;
