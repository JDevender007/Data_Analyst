-- 02_segments.sql
-- Customer segmentation: gender, age group and subscription behaviour.

SELECT
    Gender,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY Gender
ORDER BY purchase_value DESC;

SELECT
    CASE
        WHEN Age <= 25 THEN '18-25'
        WHEN Age <= 35 THEN '26-35'
        WHEN Age <= 45 THEN '36-45'
        WHEN Age <= 55 THEN '46-55'
        ELSE '56+'
    END                                    AS age_group,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value
FROM shopping_trends
GROUP BY age_group
ORDER BY purchase_value DESC;

SELECT
    "Subscription Status"                  AS subscription,
    COUNT(*)                               AS purchases,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY "Subscription Status";
