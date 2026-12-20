# Data dictionary

| Column | Type | Description |
|---|---|---|
| Campaign_ID | int | unique campaign id |
| Company | str | fictional brand |
| Campaign_Type | str | Email / Social Media / Influencer / Display / Search |
| Target_Audience | str | audience segment, e.g. 'Women 25-34' |
| Duration | int | days |
| Channel_Used | str | Facebook / Instagram / YouTube / Google Ads / Email / Website |
| Conversion_Rate | float | conversion percentage |
| Acquisition_Cost | str | USD, '$13,606.00' format |
| ROI | float | return on investment |
| Location | str | target city |
| Language | str | campaign language |
| Clicks | int | clicks |
| Impressions | int | impressions |
| Engagement_Score | int | 1-10 |
| Customer_Segment | str | customer segment |
| Date | date | campaign date |

Derived: spend = Acquisition_Cost (parsed); revenue = spend * (1 + ROI).
Source: Kaggle manishabhatt22/marketing-campaign-performance-dataset (synthetic).
