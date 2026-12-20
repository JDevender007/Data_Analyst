# Analysis Summary — Finance Analytics Dashboard

**Dataset**: SEC XBRL company fundamentals, FY2025 (USD-reported facts)
**Source**: `rowshelf/us-company-financials` (Hugging Face), SEC EDGAR derived
**Model**: 3 tables (Financials 19 cols / Company 9 / Sector 3), 8 measures, 2 relationships
**Report**: 1 page, 10 visuals, 23 field bindings — `pbir validate --all`: 0 errors, 0 warnings

## Headline numbers

| Measure | Value |
|---|---|
| Companies in fact table | 6,016 |
| Total revenue | $25.42T |
| Total net income | $2.31T |
| Aggregate net margin | 9.09% |
| Median net margin | 0.89% |
| Median return on equity | 5.1% |
| Median debt to assets | 25.2% |
| Free cash flow | $1,926.2B |
| Companies reporting revenue | 4,682 |

## The analytical story

1. **Scale changes the answer.** The aggregate net margin is
   9.09% while the median company earns
   0.89% — a 10x
   gap. A handful of mega-caps (the top 15 filers alone are
   22.5% of all revenue)
   carry the aggregate, so the typical filer is far less profitable than the
   headline suggests.
2. **Sector dispersion is enormous.** Median net margin ranges from
   Chemicals & Pharmaceuticals at -39.0% to
   Finance & Insurance at 10.0%. The negative
   tail is dominated by pre-revenue biotechs in CHE, not by
   operating losses at scale.
3. **Leverage is modest at the median.** Median long-term debt is
   25.2% of assets, but the distribution is
   skewed — finance and utility filers sit far above the median while most
   operating companies carry little long-term debt.
4. **Cash generation is real.** Free cash flow of
   $1,926.2B (operating cash flow
   $3,384.2B less capex
   $1,458.0B) shows the aggregate U.S. filer converts a
   meaningful share of earnings into cash even after heavy investment.

## Sector snapshot (by total revenue)

| Sector | Companies | Total revenue | Median margin | Median ROE |
|---|---:|---:|---:|---:|
| Consumer & Retail | 490 | $5,192.8B | 1.0% | 9.1% |
| Finance & Insurance | 1,480 | $5,017.4B | 10.0% | 7.0% |
| Technology & Electronics | 748 | $2,715.6B | -4.5% | -0.0% |
| Business Services | 797 | $2,637.6B | -2.6% | 4.7% |
| Transportation & Utilities | 393 | $2,570.4B | 5.2% | 8.0% |
| Chemicals & Pharmaceuticals | 834 | $2,331.6B | -39.0% | -30.4% |
| Manufacturing & Materials | 386 | $2,041.7B | 3.7% | 7.9% |
| Wholesale Trade | 124 | $1,707.9B | 1.0% | 7.7% |
| Healthcare & Social Assistance | 251 | $432.3B | -2.2% | 7.3% |
| Mining & Energy | 233 | $416.0B | 1.6% | 2.8% |
| Construction | 79 | $306.2B | 3.6% | 13.5% |
| Agriculture, Forestry & Fishing | 30 | $44.9B | -10.0% | 4.5% |
| Unclassified | 171 | $0.7B | 8.6% | 7.0% |

## Reproduce

```powershell
python run_analysis.py        # this pipeline
python -m pytest tests -q     # 6,016-row pinned assertions
python -m src.model_validator # TMDL + PBIR structural gate
```
