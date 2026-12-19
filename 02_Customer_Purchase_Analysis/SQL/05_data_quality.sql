-- 05_data_quality.sql
-- Data quality gate on the raw file: completeness, duplicates, ranges, domains.

-- 5a. Row count, duplicates, completeness
SELECT
    COUNT(*)                        AS rows,
    COUNT(*) - COUNT(DISTINCT "Customer ID") AS duplicate_customer_ids,
    COUNT(*) - COUNT(DISTINCT (Age, Gender, "Item Purchased", Category,
        "Purchase Amount (USD)", Location, Season, "Review Rating")) AS duplicate_records,
    SUM(CASE WHEN Age IS NULL OR Gender IS NULL OR Category IS NULL
             OR "Purchase Amount (USD)" IS NULL OR "Review Rating" IS NULL
        THEN 1 ELSE 0 END)          AS rows_with_missing_keys
FROM shopping_trends;

-- 5b. Numeric ranges
SELECT
    MIN(Age) AS age_min, MAX(Age) AS age_max,
    MIN("Purchase Amount (USD)") AS amount_min, MAX("Purchase Amount (USD)") AS amount_max,
    MIN("Review Rating") AS rating_min, MAX("Review Rating") AS rating_max
FROM shopping_trends;

-- 5c. Categorical domains
SELECT 'Gender' AS field, Gender AS value, COUNT(*) AS n FROM shopping_trends GROUP BY Gender
UNION ALL
SELECT 'Category', Category, COUNT(*) FROM shopping_trends GROUP BY Category
UNION ALL
SELECT 'Season', Season, COUNT(*) FROM shopping_trends GROUP BY Season
ORDER BY field, n DESC;
