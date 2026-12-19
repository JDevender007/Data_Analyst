-- ============================================================
-- 05 · Advanced analytics
-- Window functions, RFM, cohorts, Pareto, delivery impact.
-- ============================================================

-- 5.1 RFM segmentation (Recency/Frequency/Monetary, 5-point NTILE scores)
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
per_customer AS (
    SELECT c.customer_unique_id,
           julianday((SELECT max_ts FROM ref)) - julianday(MAX(o.purchase_ts)) AS recency_days,
           COUNT(DISTINCT o.order_id)                                         AS frequency,
           SUM(p.payment_value)                                               AS monetary
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
),
scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency_days DESC) AS r,
           NTILE(5) OVER (ORDER BY frequency)         AS f,
           NTILE(5) OVER (ORDER BY monetary)          AS m
    FROM per_customer
)
SELECT CASE
           WHEN r >= 4 AND f >= 4 THEN 'Champions'
           WHEN r >= 4 AND f = 3  THEN 'Loyal'
           WHEN r >= 4 AND f <= 2 THEN 'New / promising'
           WHEN r = 3            THEN 'Needs attention'
           WHEN r <= 2 AND f >= 3 THEN 'At risk (was valuable)'
           ELSE 'Hibernating'
       END AS segment,
       COUNT(*)                    AS customers,
       ROUND(AVG(monetary), 2)     AS avg_spend,
       ROUND(AVG(recency_days), 0) AS avg_recency_days
FROM scored
GROUP BY segment
ORDER BY customers DESC;

-- 5.2 Top 3 products per category (ROW_NUMBER partition)
WITH prod AS (
    SELECT COALESCE(p.category_en, 'unknown') AS category, oi.product_id,
           SUM(oi.price) AS revenue
    FROM order_items oi
    LEFT JOIN products p ON p.product_id = oi.product_id
    GROUP BY 1, 2
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM prod
)
SELECT category, product_id, ROUND(revenue, 2) AS revenue, rn
FROM ranked
WHERE rn <= 3
ORDER BY category, rn;

-- 5.3 Running monthly revenue total
WITH m AS (
    SELECT strftime('%Y-%m', o.purchase_ts) AS month, SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1
)
SELECT month, ROUND(revenue, 2) AS revenue,
       ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS running_total
FROM m
ORDER BY month
LIMIT 12;

-- 5.3b Whole period running total (final figure)
WITH m AS (
    SELECT strftime('%Y-%m', o.purchase_ts) AS month, SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1
)
SELECT ROUND(SUM(revenue), 2) AS total_item_revenue FROM m;

-- 5.4 Product Pareto: how many products make 80% of revenue?
WITH prod AS (
    SELECT product_id, SUM(price) AS revenue
    FROM order_items
    GROUP BY product_id
),
ranked AS (
    SELECT product_id, revenue,
           SUM(revenue) OVER (ORDER BY revenue DESC
                              ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
               / SUM(revenue) OVER () AS cum_share
    FROM prod
)
SELECT MIN(rn) AS products_for_80pct FROM (
    SELECT ROW_NUMBER() OVER (ORDER BY revenue DESC) AS rn, cum_share
    FROM ranked
) WHERE cum_share >= 0.80;

-- 5.5 Delivery delay vs customer review score
WITH d AS (
    SELECT o.order_id,
           julianday(o.delivered_customer_ts) - julianday(o.estimated_delivery_ts) AS days_vs_estimate,
           r.score
    FROM orders o
    JOIN reviews r ON r.order_id = o.order_id
    WHERE o.delivered_customer_ts IS NOT NULL
)
SELECT CASE WHEN days_vs_estimate <= 0 THEN 'On time / early'
            WHEN days_vs_estimate <= 7 THEN '1-7 days late'
            ELSE 'More than 7 days late' END AS delivery,
       COUNT(*)                    AS orders,
       ROUND(AVG(score), 2)        AS avg_review_score
FROM d
GROUP BY delivery
ORDER BY avg_review_score DESC;

-- 5.6 Cohort retention: customers by first-purchase month
WITH first_buy AS (
    SELECT c.customer_unique_id,
           MIN(strftime('%Y-%m', o.purchase_ts)) AS cohort
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
),
activity AS (
    SELECT c.customer_unique_id, strftime('%Y-%m', o.purchase_ts) AS month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY 1, 2
)
SELECT f.cohort,
       COUNT(DISTINCT f.customer_unique_id) AS cohort_size,
       COUNT(DISTINCT CASE WHEN a.month > f.cohort THEN a.customer_unique_id END) AS returned_once
FROM first_buy f
JOIN activity a ON a.customer_unique_id = f.customer_unique_id
GROUP BY f.cohort
ORDER BY f.cohort
LIMIT 24;
