-- 03_category_and_discount.sql
-- Category performance and the discount question.

SELECT
    Category,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(100.0 * SUM("Purchase Amount (USD)") / SUM(SUM("Purchase Amount (USD)")) OVER (), 1) AS pct_of_total
FROM shopping_trends
GROUP BY Category
ORDER BY purchase_value DESC;

SELECT
    "Discount Applied"                     AS discount,
    COUNT(*)                               AS purchases,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase,
    ROUND(AVG("Review Rating"), 2)          AS avg_rating
FROM shopping_trends
GROUP BY "Discount Applied";
