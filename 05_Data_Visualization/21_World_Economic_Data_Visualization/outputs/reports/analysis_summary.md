# World Economic Data Visualization - summary

- source: World Bank API v2 (5 indicators, 2000-2024, fetched by Scripts/fetch_worldbank.py)
- countries: 214 with GDP + population
- global GDP (sum of latest country values): $111,068,251,689,058

## Top 5 economies

| Country | GDP | Region | GDP/capita |
|---|---:|---|---:|
| United States | $29.30T | North America | $86,170 |
| China | $18.73T | East Asia & Pacific | $13,293 |
| Germany | $4.75T | Europe & Central Asia | $56,855 |
| Japan | $4.19T | East Asia & Pacific | $33,797 |
| India | $3.76T | South Asia | $2,591 |

## Regions

| Region | GDP share % | Countries |
|---|---:|---:|
| North America | 28.4 | 3 |
| East Asia & Pacific | 28.3 | 36 |
| Europe & Central Asia | 26.6 | 57 |
| Latin America & Caribbean | 6.3 | 41 |
| Middle East, North Africa, Afghanistan & Pakistan | 4.6 | 23 |
| South Asia | 3.9 | 6 |
| Sub-Saharan Africa | 1.8 | 48 |

- #1: **United States** ($29.30T) vs #2 China ($18.73T)
- fastest 25-year growers: **Guyana** (15.9%), **Mongolia** (13.5%), **Ethiopia** (12.8%)

## Charts

- `outputs/charts/01_top15_gdp.png`
- `outputs/charts/02_region_share.png`
- `outputs/charts/03_gdp_growth_major.png`
- `outputs/charts/04_bubble_growth_vs_wealth.png`
- `outputs/charts/05_top15_population.png`
- `outputs/charts/06_inflation_heatmap.png`
- `outputs/charts/07_unemployment.png`
- `outputs/charts/08_cagr_quadrant.png`
- `outputs/charts/09_inflation_vs_unemployment.png`
- `outputs/charts/10_interactive_gdp_map.html`
- `outputs/charts/11_interactive_growth_trends.html`