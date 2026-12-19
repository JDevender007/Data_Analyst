# Retail Sales Analysis - summary

## Key metrics

- orders: 5009
- rows: 9994
- customers: 793
- sales: 2297200.86
- profit: 286397.02
- margin_pct: 12.47
- avg_discount_pct: 15.6
- loss_making_rows: 1871
- loss_share_pct: 18.7
- avg_ship_days: 4.0

## Worst sub-categories by profit

| Sub-category | Profit | Margin % |
|---|---:|---:|
| Tables | -17725.48 | -8.6 |
| Bookcases | -3472.56 | -3.0 |
| Supplies | -1189.1 | -2.5 |

## Discount impact

| Band | Rows | Sales | Profit | Margin % |
|---|---:|---:|---:|---:|
| 0% | 4798 | 1087908.47 | 320987.6 | 29.5 |
| 1-20% | 3803 | 846522.24 | 100785.47 | 11.9 |
| 21-40% | 460 | 234137.9 | -35817.47 | -15.3 |
| 41%+ | 933 | 128632.25 | -99558.59 | -77.4 |

## Charts

- `outputs/charts/01_monthly_sales_profit.png`
- `outputs/charts/02_category_sales_profit.png`
- `outputs/charts/03_subcategory_profit.png`
- `outputs/charts/04_region_sales.png`
- `outputs/charts/05_discount_margin.png`
- `outputs/charts/06_top_products.png`
- `outputs/charts/07_segment_mix.png`
- `outputs/charts/08_ship_days.png`