# Supply Chain Analytics Summary

DataCo order extract · 180,519 order lines · 65,752 orders ·
118 products · 23 regions in 5 markets ·
2015-01-01 → 2018-02-06.

## Headline measures

| Measure | Value |
|---|---:|
| Order lines | 180,519 |
| Orders | 65,752 |
| Total sales | $36,784,735.13 |
| Total profit | $3,966,902.97 |
| Profit margin | 10.78% |
| Late delivery rate | 54.83% |
| Avg shipping days | 3.50 |
| Avg delay vs promise | +0.57 days |

## Findings

1. **Faster shipping modes are late MORE often.** First Class promises 1 day
   and delivers late 95.3% of the time (actual 2.0 days);
   Standard Class promises 4 days and is late only 38.1%
   (actual 4.0 days). The late flag compares against a tight promise,
   not against slow operations - the average delay is +1.0 day
   for First Class vs -0.0 for Standard.
2. **Latency is systemic, not regional.** Market late rates span only
   0.85 percentage points (54.4% - 55.2%) across all five markets,
   while sales range from $2.3M (Africa) to
   $10.9M (Europe). Fixing one region would not move the metric.
3. **Profit is carried by a minority of lines.** 18.7% of order lines
   lose money: $-3,883,547 of losses against
   $7,850,450 of gross profit, leaving $3,966,903 net.
4. **Department concentration.** The best department by profit is
   **Fan Shop** ($1,834,155, margin
   10.7%); the worst is **Book Shop**
   ($883, margin 7.0%).
5. **Seasonality is mild.** The strongest month is 2017-09
   ($1.14M) and the weakest is 2018-01
   ($0.33M) - a supply chain that is fairly steady
   across the calendar.

## Data quality notes

- Raw DataCo file: 180,519 rows x 53 columns (84.5 MB). This repo ships a
  19-column curated extract of all rows; the exact column mapping is in
  `Dataset/raw/data_dictionary.md`.
- `Benefit_per_order` differs from `Order_Profit_Per_Order` by ~$0.01 in total;
  the model keeps `Order_Profit_Per_Order` as Profit and documents the choice.
- Product descriptions are empty for every row in the source and were dropped.
- Dates were normalised from M/D/Y to ISO 8601 in the extract.
