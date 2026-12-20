# Marketing Analytics Summary

UCI Online Shoppers Purchasing Intention extract · 12,330 sessions ·
10 observed months · 20 traffic sources.

## Headline measures

| Measure | Value |
|---|---:|
| Sessions | 12,330 |
| Conversions | 1,908 |
| Conversion rate | 15.47% |
| Avg page value | 5.889 |
| Avg bounce rate | 2.22% |
| Avg exit rate | 4.31% |
| Avg session minutes | 21.8 |
| Pages per session | 34.6 |

## Findings

1. **Page value is the strongest purchase signal.** Sessions with Page Values = 0
   convert at 3.9%; the 100+ band converts at
   86.6%. Only 22.1% of sessions have any
   page value, yet they carry 80.6% of all conversions.
2. **Seasonality dominates the month cut.** Nov converts at
   25.4% (760 of 2,998 sessions) while
   Feb converts at 1.6%. The two months differ by
   16x.
3. **New visitors convert at nearly twice the returning rate.**
   New: 24.9% (422/1,694) vs returning:
   13.9% (1,470/10,551). Returning traffic is
   86% of all sessions - the site depends on a visitor pool that
   buys rarely.
4. **Exit rate is monotone against conversion.** The lowest exit-rate quintile converts at
   27.2%; the highest at 2.2%.
5. **Traffic sources differ in quality, not just volume.** The busiest source
   (Traffic source 2: 3,913 sessions) converts at
   21.6%; the best source by rate
   (Traffic source 16, 3 sessions) converts at
   33.3%.

## Data quality notes

- 125 exact-duplicate rows are kept: sessions can genuinely share identical
  feature vectors, and UCI documents no de-duplication rule.
- Only 10 of 12 months appear in the extract (no January or April); the Month
  dimension still contains all 12 so the model stays calendar-complete.
- Operating system, browser, region and traffic codes are anonymised by UCI -
  the model labels them generically rather than inventing channel names.
