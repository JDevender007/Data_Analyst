# Customer Purchase Behaviour - analysis summary

## Cleaning log

- raw_rows: 99441
- duplicate_orders_removed: 0
- invalid_status_removed: 1239
- missing_customer_removed: 0
- orders_without_value: 1
- clean_rows: 98201
- customers: 94985
- bad_timestamps_removed: 0
- revenue: 15738448.91

## Key metrics

- orders: 98201
- customers: 94985
- revenue: 15738448.91
- avg_order_value: 160.27
- repeat_customers: 2887
- repeat_rate_pct: 3.04
- avg_orders_per_customer: 1.034
- avg_monetary: 165.69

## RFM segments

| Segment | Customers | Avg monetary | Avg recency (days) |
|---|---:|---:|---:|
| At risk (was valuable) | 22743 | 167.74 | 400.0 |
| Needs attention | 18997 | 156.98 | 225.0 |
| Hibernating | 15251 | 163.1 | 401.0 |
| Loyal / promising | 15230 | 165.14 | 96.0 |
| Champions | 15157 | 177.61 | 95.0 |
| New | 7607 | 163.91 | 96.0 |

## Top categories

| Category | Orders | Revenue |
|---|---:|---:|
| health_beauty | 8765 | 1438425.84 |
| watches_gifts | 5587 | 1299701.6 |
| bed_bath_table | 9310 | 1242110.12 |
| sports_leisure | 7636 | 1146780.53 |
| computers_accessories | 6635 | 1050881.11 |
| furniture_decor | 6306 | 896654.93 |
| housewares | 5784 | 771621.65 |
| cool_stuff | 3587 | 704630.59 |
| auto | 3855 | 678978.69 |
| garden_tools | 3456 | 575887.81 |

## Charts

- `outputs/charts/01_orders_per_customer.png`
- `outputs/charts/02_monthly_revenue.png`
- `outputs/charts/03_top_states.png`
- `outputs/charts/04_top_categories.png`
- `outputs/charts/05_rfm_segments.png`
- `outputs/charts/06_monetary_distribution.png`
- `outputs/charts/07_rfm_heatmap.png`