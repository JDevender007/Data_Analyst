-- 04_data_quality.sql
-- Post-cleaning integrity checks.
SELECT
    COUNT(*)                          AS rows,
    COUNT(*) - COUNT(DISTINCT (invoice, stock_code, invoice_date, quantity, price)) AS duplicate_lines,
    SUM(CASE WHEN quantity <= 0 OR price <= 0 THEN 1 ELSE 0 END) AS invalid_quantity_or_price,
    SUM(CASE WHEN invoice_date IS NULL THEN 1 ELSE 0 END)        AS missing_dates,
    MIN(invoice_date)                 AS first_sale,
    MAX(invoice_date)                 AS last_sale
FROM transactions;
