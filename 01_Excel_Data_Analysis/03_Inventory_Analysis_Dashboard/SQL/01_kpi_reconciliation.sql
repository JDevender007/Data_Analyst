-- 01_kpi_reconciliation.sql
-- Dashboard KPIs, recomputed independently.
-- Expected: 5,036 records | 652,394,185.46 inventory value | 2,586,975 units in stock
--           1,252,744 units sold | 1,737 overstock | 1,161 understock
SELECT
    COUNT(*)                               AS records,
    ROUND(SUM(inventory_value), 2)         AS total_inventory_value,
    SUM(inventory_level)                   AS units_in_stock,
    SUM(units_sold)                        AS units_sold,
    SUM(CASE WHEN stock_status = 'Overstock' THEN 1 ELSE 0 END)   AS overstock_records,
    SUM(CASE WHEN stock_status = 'Understock' THEN 1 ELSE 0 END)  AS understock_records,
    ROUND(AVG(stock_to_sales_ratio), 2)     AS avg_stock_to_sales
FROM inventory;
