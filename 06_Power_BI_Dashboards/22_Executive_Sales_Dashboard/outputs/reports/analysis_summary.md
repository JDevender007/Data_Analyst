# Executive Sales Dashboard - Analysis Summary

## 1. Dataset

- Source: Sample Superstore workbook, mirrored to CSV (9,994 order lines).
- Grain: one row per order line; 5,009 distinct orders, 793 customers, 1,862 products.
- Dimensions: 3 categories / 17 sub-categories, 4 regions, 3 segments.

## 2. Headline KPIs (pandas equivalents of the model measures)

- Total Sales: **$2,297,200.86**
- Total Profit: **$286,397.02** (margin 12.47%)
- Total Orders: **5,009**  |  Average order value: **$458.61**
- Average discount: 15.62%  |  Units sold: 37,873

## 3. Findings

- Sales grew from $484,247 (2014) to $733,215 (2017); YoY growth +20.4% in the final year.
- Margin recovered from 10.23% (2014) to a peak of 13.43% (2016), then eased to 12.74% in 2017 - average discount rates stayed flat near 15.6% throughout, so the margin swing came from product/segment mix, not from deeper discounting.
- West leads on sales ($725,458) with a healthy 14.94% margin; Central has the thinnest regional margin (7.92%) and South is the smallest region ($391,722).
- Top sub-category: Phones ($330,007); Tables destroys value in the top 10 (-$17,725 profit on $206,966 of sales, -8.56%).

## 4. Semantic model (TMDL) validation

| Table | Columns | Measures | Partition |
|---|---|---|---|
| Orders | 21 | 9 | yes |
| Date | 7 | 0 | yes |
| Customer | 3 | 0 | yes |
| Product | 4 | 0 | yes |

- Relationships: 3 (Orders -> Date, Customer, Product).
- Model refs match table files: yes (4 tables).

### Measures defined in the model

| Measure | DAX | Format | Table |
|---|---|---|---|
| Total Sales | `SUM ( Orders[Sales] )` | `$#,0` | Orders
| Total Orders | `DISTINCTCOUNT ( Orders[Order ID] )` | `#,0` | Orders
| Total Quantity | `SUM ( Orders[Quantity] )` | `#,0` | Orders
| Total Profit | `SUM ( Orders[Profit] )` | `$#,0` | Orders
| Profit Margin % | `DIVIDE ( [Total Profit], [Total Sales] )` | `0.0%` | Orders
| Avg Order Value | `DIVIDE ( [Total Sales], [Total Orders] )` | `$#,0.00` | Orders
| Avg Discount | `AVERAGE ( Orders[Discount] )` | `0.0%` | Orders
| Sales Last Year | `CALCULATE ( [Total Sales], REMOVEFILTERS ( 'Date' ), 'Date'[Year] = MAX ( 'Date'[Year] ) - 1 )` | `$#,0` | Orders
| YoY Growth % | `DIVIDE ( [Total Sales] - [Sales Last Year], [Sales Last Year] )` | `0.0%` | Orders

## 5. Report (PBIR) validation

- Page: **Executive Dashboard**, 10 visuals, 16 field bindings - all resolve to model fields (cross-checked in Python and by `pbir validate --all`).
- Layout: title banner + 4 KPI cards, monthly trend line, sub-category bar, regional detail table, segment donut, category slicer; nothing outside the 1280x720 canvas and no overlapping visuals.

## 6. Deliverables

- `outputs\charts\dashboard_layout.png` - report layout preview.
- `outputs\charts\semantic_model_erd.png` - star-schema diagram.
- `outputs\charts\annual_sales_margin.png` - annual sales vs margin.
- `ExecutiveSales.pbip` - open in Power BI Desktop (developer mode).
