-- 01_kpi_reconciliation.sql
-- Dashboard KPIs, recomputed independently.
-- Expected: 331,456 records | R$ 396,230,490.18 | max 209,948 | 14,110 negatives | min -6,683.44
SELECT
    COUNT(*)                          AS records,
    ROUND(SUM(amount), 2)              AS total_expenses_brl,
    ROUND(AVG(amount), 2)              AS avg_expense,
    MAX(amount)                       AS largest_expense,
    SUM(CASE WHEN amount < 0 THEN 1 ELSE 0 END) AS negative_adjustments,
    MIN(amount)                       AS most_negative
FROM expenses;
