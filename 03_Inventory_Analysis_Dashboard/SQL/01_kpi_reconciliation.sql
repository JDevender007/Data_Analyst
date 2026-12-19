-- 01_kpi_reconciliation.sql
-- Headline numbers for the Excel dashboard, recomputed from the cleaned transactions.
-- Expected: revenue = 19,675,940.59 GBP | units = 11,188,234 | SKUs = 4,737 | invoices = 39,568
SELECT
    COUNT(*)                     AS rows,
    ROUND(SUM(revenue), 2)        AS total_revenue_gbp,
    SUM(quantity)                AS total_units,
    COUNT(DISTINCT stock_code)   AS skus,
    COUNT(DISTINCT invoice)      AS invoices,
    COUNT(DISTINCT customer_id)  AS customers
FROM transactions;
