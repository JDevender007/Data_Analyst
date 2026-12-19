-- 01_kpi_reconciliation.sql
-- Headline KPIs, identical in definition to the six KPI cards on the Excel Dashboard.
-- Expected values come from Independent recomputation; they must match the workbook:
--   total_purchase_value = 233081, total_customers = 3900, avg_purchase = 59.76,
--   avg_review_rating = 3.75, subscription_rate_pct = 27.0, discount_rate_pct = 43.0
SELECT
    COUNT(*)                                   AS total_customers,
    SUM("Purchase Amount (USD)")               AS total_purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)      AS avg_purchase,
    ROUND(AVG("Review Rating"), 2)              AS avg_review_rating,
    ROUND(100.0 * AVG(CASE WHEN "Subscription Status" = 'Yes' THEN 1 ELSE 0 END), 1) AS subscription_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN "Discount Applied" = 'Yes' THEN 1 ELSE 0 END), 1)    AS discount_rate_pct
FROM shopping_trends;
