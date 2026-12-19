-- 04_purchase_behavior.sql
-- How they buy: payment, season, discount and frequency.

-- 4a. Payment method
SELECT
    "Payment Method"                       AS payment_method,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value
FROM shopping_trends
GROUP BY "Payment Method"
ORDER BY purchases DESC;

-- 4b. Season
SELECT
    Season,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY Season
ORDER BY purchase_value DESC;

-- 4c. Discount impact: does a discount lift the basket?
SELECT
    "Discount Applied"                     AS discount,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY "Discount Applied"
ORDER BY discount;

-- 4d. Purchase frequency
SELECT
    "Frequency of Purchases"               AS frequency,
    COUNT(*)                               AS customers,
    SUM("Purchase Amount (USD)")           AS purchase_value
FROM shopping_trends
GROUP BY "Frequency of Purchases"
ORDER BY purchase_value DESC;

-- 4e. Top states
SELECT
    Location,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value
FROM shopping_trends
GROUP BY Location
ORDER BY purchase_value DESC
LIMIT 15;
