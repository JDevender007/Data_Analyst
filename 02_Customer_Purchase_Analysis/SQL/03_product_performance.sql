-- 03_product_performance.sql
-- What sells: category and item level revenue, plus concentration.

-- 3a. Category performance with share of total revenue
SELECT
    Category,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value,
    ROUND(100.0 * SUM("Purchase Amount (USD)")
          / SUM(SUM("Purchase Amount (USD)")) OVER (), 1) AS pct_of_total,
    ROUND(AVG("Purchase Amount (USD)"), 2)  AS avg_purchase
FROM shopping_trends
GROUP BY Category
ORDER BY purchase_value DESC;

-- 3b. Top 10 items by revenue
SELECT
    "Item Purchased"                       AS item,
    Category,
    COUNT(*)                               AS purchases,
    SUM("Purchase Amount (USD)")           AS purchase_value
FROM shopping_trends
GROUP BY "Item Purchased", Category
ORDER BY purchase_value DESC
LIMIT 10;

-- 3c. Revenue concentration: how many items cover 80% of revenue?
WITH item_totals AS (
    SELECT
        "Item Purchased"                   AS item,
        SUM("Purchase Amount (USD)")       AS purchase_value
    FROM shopping_trends
    GROUP BY "Item Purchased"
), ranked AS (
    SELECT
        item,
        purchase_value,
        SUM(purchase_value) OVER (ORDER BY purchase_value DESC
                                  ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
            / SUM(purchase_value) OVER ()  AS cumulative_share
    FROM item_totals
)
SELECT item, purchase_value, ROUND(100.0 * cumulative_share, 1) AS cumulative_pct
FROM ranked
ORDER BY purchase_value DESC;
