-- ============================================================
-- 04 · Customer lifetime value (CLV) - historical monetary value
-- CLV here = total paid by the person (historical, not predictive).
-- ============================================================

-- 4.1 Monetary distribution
WITH per_customer AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS monetary
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
)
SELECT COUNT(*) AS customers,
       ROUND(MIN(monetary), 2) AS min,
       ROUND(AVG(monetary), 2) AS avg,
       ROUND(MAX(monetary), 2) AS max
FROM per_customer;

-- 4.2 Revenue concentration: share paid by the top deciles
WITH per_customer AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS monetary
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
),
deciles AS (
    SELECT monetary, NTILE(10) OVER (ORDER BY monetary DESC) AS decile
    FROM per_customer
)
SELECT decile,
       COUNT(*) AS customers,
       ROUND(SUM(monetary), 2) AS value,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS pct_of_value
FROM deciles
GROUP BY decile
ORDER BY decile;

-- 4.3 CLV by first-purchase cohort
WITH first_buy AS (
    SELECT c.customer_unique_id, MIN(strftime('%Y-%m', o.purchase_ts)) AS cohort
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
),
monetary AS (
    SELECT c.customer_unique_id, SUM(p.payment_value) AS value
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
)
SELECT f.cohort, COUNT(*) AS customers, ROUND(AVG(m.value), 2) AS avg_clv
FROM first_buy f JOIN monetary m ON m.customer_unique_id = f.customer_unique_id
GROUP BY f.cohort
ORDER BY f.cohort
LIMIT 24;
