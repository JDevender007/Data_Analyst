# Data dictionary

DataCo Smart Supply Chain order extract. One row per order line over 2015-2018.
This repo ships a curated 19-column extract of all 180,519 rows
(`dataCo_supply_chain_curated.csv`); the original file has 53 columns and is
one public download away (see `SOURCE_README.md`).

| Column | Type | Description |
|---|---|---|
| Order Id | int | Order identifier; an order spans several lines |
| Order Line Id | int | Unique per row (the grain) |
| Order Date | date (ISO) | Date the order was placed |
| Shipping Date | date (ISO) | Date the order shipped |
| Market | str | Macro market: Africa, Europe, LATAM, Pacific Asia, USCA |
| Order Region | str | 23 order regions (each belongs to exactly one market) |
| Department | str | Merchandising department (11 values) |
| Category | str | Product category (50 values) |
| Product | str | Product name (118 products) |
| Product Key | int | Product card id (118 values, 1:1 with product name) |
| Shipping Mode | str | Same Day / First Class / Second Class / Standard Class |
| Delivery Status | str | Late delivery / Advance shipping / Shipping on time / Shipping canceled |
| Late Delivery Risk | int | 1 when Delivery Status = Late delivery (verified identical) |
| Days Shipping Real | int | Actual days between order and shipment |
| Days Shipping Scheduled | int | Promised days for the mode: 0 / 1 / 2 / 4 |
| Quantity | int | Units ordered |
| Sales | float | Line revenue, USD |
| Discount | float | Discount applied, USD |
| Profit | float | Line profit, USD (can be negative) |

## What was dropped from the 53-column original

| Group | Columns | Why |
|---|---|---|
| Customer PII | Customer_Email, Customer_Fname, Customer_Lname, Customer_Password, Customer_Street, Customer_Zipcode, Customer_City, Customer_State | Not needed for supply chain analysis |
| Product media | Product_Image, Product_Description | Image is a URL; description is empty for all rows |
| Location detail | Latitude, Longitude, Order_Zipcode | Order_Zipcode is 86% null; region/market is the analytical grain |
| Order attributes | Type (payment type), Order_Status, Customer_Segment, Order_Country, Order_City, Order_State | Outside the dashboard scope (documented cut, not a data-quality fix) |
| Duplicates | Benefit_per_order, Sales_per_customer, Order_Item_Total, Product_Price, ... | Keep one canonical column per concept (Profit = Order_Profit_Per_Order) |

## Notes

- `Order Line Id` is unique: 180,519 of 180,519.
- Dates were normalised from `M/D/Y` to ISO 8601 in the extract.
- `Benefit_per_order` and `Order_Profit_Per_Order` differ by about $0.01 in
  total; the model keeps `Order_Profit_Per_Order`.
- 2018 contains January only (the order window ends 2018-01-31), so 2018 is a
  partial year by construction.

Source: DataCo Smart Supply Chain (Kaggle), mirrored on Hugging Face.
