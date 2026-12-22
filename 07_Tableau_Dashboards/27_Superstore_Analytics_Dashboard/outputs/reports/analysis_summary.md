# Superstore Analytics Summary

Superstore order extract · 9,994 order lines · 5,009 orders ·
793 customers · 1,862 products · 48 months.

## Headline measures

| Measure | Value |
|---|---:|
| Order lines | 9,994 |
| Orders | 5,009 |
| Customers | 793 |
| Total sales | $2,297,200.86 |
| Total profit | $286,397.02 |
| Profit margin | 12.47% |
| Avg discount | 15.62% |
| Loss-making lines | 18.72% |

## Findings

1. **Discounts above 20% destroy profit.** Lines with no discount earn a
   29.5% margin with zero loss-making lines; the 51%+
   band runs at -119.2% with
   100% of lines losing money. The margin cliff sits
   between the 11-20% and 21-30% bands.
2. **Growth hides the loss.** 1,871 lines (18.7%) lose
   $156,131, cutting $442,528 of gross profit to
   $286,397 net.
3. **Furniture sells but barely earns.** Technology margin 17.4%,
   Office Supplies 17.0%,
   Furniture only 2.5% on $742,000 of sales.
4. **Region quality differs.** West earns $108,418
   (14.9%) while Central earns
   $39,706 (7.9%) on less sales.
5. **Sub-category extremes.** Tables loses
   $17,725; Copiers earns
   $55,618.

## Workbook validation

- Tableau semantic validator (toolkit): 8/8 checks passed
- Official Tableau 2026.1 XSD: only the documented 2025.x `explain-data` note
- Project content validator: TWB declares the CSV's 21 columns in
  all 4 locations; 5 worksheets; all dashboard zones resolve
- **Not verified**: the workbook was not opened in Tableau Desktop (not installed
  in this environment).
