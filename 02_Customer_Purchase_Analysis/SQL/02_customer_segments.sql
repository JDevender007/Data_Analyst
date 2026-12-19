-- 02_customer_segments.sql
-- Who buys: revenue and behaviour by gender and by age group.
-- The age buckets mirror the Age Group column in the Excel Cleaned_Data table.

-- 2a. Gender
SELECT
    Gender,
    COUNT(*)                               AS customers,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase,
    ROUND(AVG("Review Rating"), 2)          AS avg_rating,
    ROUND(AVG("Previous Purchases"), 1)     AS avg_previous_purchases
FROM shopping_trends
GROUP BY Gender
ORDER BY purchase_value DESC;

-- 2b. Age group
SELECT
    CASE
        WHEN Age <= 25 THEN '18-25'
        WHEN Age <= 35 THEN '26-35'
        WHEN Age <= 45 THEN '36-45'
        WHEN Age <= 55 THEN '46-55'
        ELSE '56+'
    END                                    AS age_group,
    COUNT(*)                               AS customers,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY age_group
ORDER BY purchase_value DESC;

-- 2c. Subscription status: does subscribing change basket size?
SELECT
    "Subscription Status"                  AS subscription,
    COUNT(*)                               AS customers,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY "Subscription Status"
ORDER BY purchase_value DESC;
