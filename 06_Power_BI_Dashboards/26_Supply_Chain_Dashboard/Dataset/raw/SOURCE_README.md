# Source provenance

- **Dataset**: DataCo Smart Supply Chain for Big Data Analysis
- **Original page**: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis
- **Download mirror**: https://huggingface.co/datasets/alalfi/SupplyChainDataset
  (file `DataCoSupplyChainDataset1.csv`, 84.5 MB, 180,519 rows x 53 columns)
- **Licence**: as published by the DataCo / Kaggle source; the mirror adds no
  extra restrictions.
- **Shipped file**: `dataCo_supply_chain_curated.csv` (180,519 rows x 19
  columns, ~30.8 MB) - same rows, the 19 analytical columns, dates in ISO 8601.

## Regenerating the curated extract

```python
import pandas as pd

KEEP = {
    "Order_Id": "Order Id", "Order_Item_Id": "Order Line Id",
    "order_date_(DateOrders)": "Order Date", "shipping_date_(DateOrders)": "Shipping Date",
    "Market": "Market", "Order_Region": "Order Region",
    "Department_Name": "Department", "Category_Name": "Category",
    "Product_Name": "Product", "Product_Card_Id": "Product Key",
    "Shipping_Mode": "Shipping Mode", "Delivery_Status": "Delivery Status",
    "Late_delivery_risk": "Late Delivery Risk",
    "Days_for_shipping_(real)": "Days Shipping Real",
    "Days_for_shipment_(scheduled)": "Days Shipping Scheduled",
    "Order_Item_Quantity": "Quantity", "Sales": "Sales",
    "Order_Item_Discount": "Discount", "Order_Profit_Per_Order": "Profit",
}
df = pd.read_csv("DataCoSupplyChainDataset.csv", encoding="latin-1", low_memory=False)
out = df[list(KEEP)].rename(columns=KEEP)
for c in ("Order Date", "Shipping Date"):
    out[c] = pd.to_datetime(out[c], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
out.to_csv("dataCo_supply_chain_curated.csv", index=False)
```

Column meanings and the full list of dropped columns are in `data_dictionary.md`.
