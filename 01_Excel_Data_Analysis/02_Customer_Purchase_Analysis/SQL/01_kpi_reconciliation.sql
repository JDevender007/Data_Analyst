-- 01_kpi_reconciliation.sql
-- Dashboard KPIs, recomputed independently.
-- Expected: 3,900 purchases | $233,081 | avg 59.76 | rating 3.75 | subscription 27.0% | discount 43.0%
SELECT
    COUNT(*)                                   AS purchases,
    SUM("Purchase Amount (USD)")               AS total_purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)      AS avg_purchase,
    ROUND(AVG("Review Rating"), 2)              AS avg_review_rating,
    ROUND(100.0 * AVG(CASE WHEN "Subscription Status" = 'Yes' THEN 1 ELSE 0 END), 1) AS subscription_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN "Discount Applied" = 'Yes' THEN 1 ELSE 0 END), 1)    AS discount_rate_pct
FROM shopping_trends;
