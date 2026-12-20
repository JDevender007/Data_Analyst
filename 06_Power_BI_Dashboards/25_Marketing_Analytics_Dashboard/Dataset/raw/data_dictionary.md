# Data dictionary

Online Shoppers Purchasing Intention dataset (UCI Machine Learning Repository,
id 468). One row per user session on an e-commerce site over a one-year period.
12,330 sessions x 18 columns, no missing values.

| Column | Type | Description |
|---|---|---|
| Administrative | int | Number of administrative pages visited in the session |
| Administrative_Duration | float | Total seconds spent on administrative pages |
| Informational | int | Number of informational pages visited |
| Informational_Duration | float | Total seconds spent on informational pages |
| ProductRelated | int | Number of product-related pages visited |
| ProductRelated_Duration | float | Total seconds spent on product-related pages |
| BounceRates | float | Average bounce rate of the pages visited (0-0.2) |
| ExitRates | float | Average exit rate of the pages visited (0-0.2) |
| PageValues | float | Average value of the pages visited before completing an e-commerce transaction |
| SpecialDay | float | Closeness of the session date to a special day (Mother's Day, Valentine's), 0-1 |
| Month | str | Month of the session (abbreviated; "June" spelled out in the raw file) |
| OperatingSystems | int | Anonymised operating-system code |
| Browser | int | Anonymised browser code |
| Region | int | Anonymised geographic region code |
| TrafficType | int | Anonymised traffic-source code |
| VisitorType | str | Returning_Visitor / New_Visitor / Other |
| Weekend | bool | Whether the session happened on a weekend |
| Revenue | bool | **Target**: True if the session ended in a purchase |

## Derived columns (in the semantic model and `src/data_loader.py`)

| Column | Definition |
|---|---|
| Converted | `Revenue` as 1/0 (int) |
| Total Pages | Administrative + Informational + ProductRelated |
| Total Duration | Sum of the three duration columns (seconds) |
| Page Value Band | 0 (no value) / 0-10 / 10-50 / 50-100 / 100+ |
| Month Key | 3-letter month code ("June" normalised to "Jun") |

## Notes

- 125 exact-duplicate rows are present. They are kept: two sessions can share
  identical feature vectors (especially short zero-page sessions), and the
  dataset documents no de-duplication rule.
- Only 10 months appear (no January or April), so month comparisons are
  within-observed-months only.
- OperatingSystems / Browser / Region / TrafficType are anonymised by UCI; the
  numeric codes carry no public mapping, so the model labels them
  "Traffic source N" rather than inventing names.

Source: UCI Machine Learning Repository, "Online Shoppers Purchasing Intention
Dataset" (C. Sakar & Y. Kastro). Licence: CC BY 4.0.
