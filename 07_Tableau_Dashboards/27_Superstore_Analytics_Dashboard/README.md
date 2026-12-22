<div align="center">

# 📦 Superstore Analytics Dashboard (Tableau)

### The first Tableau project: a hand-assembled Tableau workbook (`Superstore.twb`, XML) built from validated toolkit snippets on the classic Superstore extract — 5 worksheets + 1 dashboard, declared against the CSV in all four required locations and checked with Tableau's own semantic and XSD validators, plus a Python analysis twin.

![Tableau](https://img.shields.io/badge/Tableau-TWB%20%C2%B7%20TWBX-E97627?style=for-the-badge&logo=tableau&logoColor=white)
![Python](https://img.shields.io/badge/Python-pandas%20%C2%B7%20pytest-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/pytest-24%20passed-success?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)

</div>

---

## 📌 Overview

Project 27 of the 50-project portfolio (first project of the Tableau category). Tableau is **not installed** in this environment, so the workbook is treated exactly like the PBIP projects: a plain-text artifact (`Tableau/Superstore.twb` is XML) assembled from the toolkit's validated snippet library, checked by Tableau's official XSD plus the toolkit's semantic validator, and paired with a Python twin that reproduces every worksheet's numbers.

The analytical headline: **discounts above 20% destroy profit.** Undiscounted lines earn a **29.5%** margin with zero loss-making rows; the 51%+ band runs at **−119%** with every row losing money. The headline 12.5% margin hides **1,871 lines** that lose **$156k**.

## 🎯 Business Problem

- The dashboard's headline profit looks healthy, but profit is unevenly distributed and discounts are the suspected driver.
- Categories sell very differently from how they earn: Furniture moves $742k but returns a 2.5% margin.
- Regional teams need to know if the gap is a sales problem or a margin problem.
- The business needs one Tableau view for sales, profit, segments and the discount cliff.

## 🎯 Objectives

- Build a single-CSV Tableau datasource for the 21-column Superstore extract.
- Author 5 worksheets (sales by category, profit by region, monthly sales trend, sales by segment, profit by sub-category) and one dashboard.
- Keep the workbook honest to Tableau's content model: strict element order, `zone-style` last, unique ids, lowercase hex colours.
- Validate with Tableau's official XSD, the toolkit's semantic validator and a project-level content validator.

## ❓ Business Questions

1. Where does sales volume come from, and does it match where profit comes from?
2. At what discount level does profit turn negative?
3. Which region and segment earn the most?
4. Which sub-categories lose money?
5. How do sales and profit evolve over time?

---

## 📊 Dataset

| Property | Value |
|---|---|
| File | `Dataset/raw/superstore.csv` (9,994 × 21) |
| Source | Superstore order extract (classic Tableau sample), via Hugging Face `An-j96/SuperstoreData` |
| Grain | One row per order line |
| Period | 2014-01 → 2017-12 (48 months) |
| Orders / customers / products | **5,009** / **793** / **1,862** |
| Geography | 4 regions · 49 states · 531 cities |
| Product hierarchy | 3 categories · 17 sub-categories |
| Missing values | 0 |

Data-quality notes:
- Dates parsed from `M/D/Y` strings to typed dates in the twin (`%m/%d/%Y`).
- The head of the file starts in 2016, but the true range is 2014–2017: the twin pins **min and max**, not the first rows.
- `Row ID` is unique per line; measures (`Sales`, `Profit`, `Discount`, `Quantity`) are numeric with no nulls.

## 🛠️ Technologies

Tableau workbook XML (TWB/TWBX) · official Tableau 2026.1 XSD · toolkit Tableau validators · Python 3.13 · pandas · Matplotlib · pytest · Jupyter.

## 📁 Folder Structure

```text
27_Superstore_Analytics_Dashboard/
├── Dataset/raw/superstore.csv       # 9,994 x 21
├── Tableau/
│   ├── Superstore.twb               # hand-assembled workbook (5 sheets + dashboard)
│   └── Superstore.twbx              # packaged workbook (twb + csv)
├── src/
│   ├── data_loader.py               # CSV load + typed dates + cardinality snapshot
│   ├── analysis.py                  # every worksheet aggregate + discount bands
│   ├── twb_validator.py             # TWB <-> CSV content contract
│   └── visualization.py             # 8 charts incl. dashboard layout preview
├── notebooks/superstore_analysis.ipynb  # (executed, 0 errors)
├── outputs/charts/                  # sales_by_category, profit_by_region,
│                                    # sales_by_segment, monthly_sales,
│                                    # profit_by_subcategory, discount_vs_profit,
│                                    # top_customers, dashboard_layout
├── outputs/processed_data/          # kpis.json + 6 CSV cuts
├── outputs/reports/analysis_summary.md
├── tests/test_project.py            # 24 tests (data + TWB + toolkit validators)
├── run_analysis.py
└── requirements.txt
```

---

## ⚙️ Methodology

1. **Acquire** the Superstore extract.
2. **Profile** the columns, cardinalities and the true date range.
3. **Model** the workbook: one textscan connection to `superstore.csv`, 21 columns declared in `relation > columns`, `metadata-records`, `object-graph` and datasource-level `column`s.
4. **Assemble** the worksheets and dashboard from the toolkit's validated snippet library (bar, sorted bar, line, pie, stacked bar, multi-sheet layout), renaming every field to a Superstore field, fixing captions and regenerating all ids and UUIDs.
5. **Validate** with the toolkit's semantic validator, the official Tableau XSD, and a project content validator (field references resolve, zones point at real sheets, windows cover every sheet).
6. **Package** as `.twbx` (ZIP of the TWB + CSV) and cross-check every aggregate in pandas.

---

## 📈 Key Results (verified run output)

### Headline measures
| KPI | Value |
|---|---:|
| Order lines | 9,994 |
| Orders | 5,009 |
| Customers | 793 |
| Total Sales | $2,297,200.86 |
| Total Profit | $286,397.02 |
| Profit Margin | 12.47% |
| Avg Discount | 15.62% |
| Loss-making lines | 18.72% |

### The discount cliff
| Discount band | Lines | Margin | Loss-making share |
|---|---:|---:|---:|
| 0% | 4,798 | **+29.5%** | 0% |
| 1-10% | 94 | 16.6% | 4.3% |
| 11-20% | 3,709 | 11.6% | 14.0% |
| 21-30% | 227 | **−10.0%** | 91.6% |
| 31-40% | 233 | −19.4% | 88.8% |
| 41-50% | 77 | −35.7% | 100% |
| 51%+ | 856 | **−119.2%** | 100% |

### Category and region
| Cut | Sales | Profit | Margin |
|---|---:|---:|---:|
| Technology | $836,154 | $145,455 | 17.4% |
| Furniture | $741,976 | $18,451 | **2.5%** |
| Office Supplies | $719,047 | $122,491 | 17.0% |
| West (region) | $725,458 | **$108,418** | 14.9% |
| Central (region) | $501,240 | $39,706 | **7.9%** |

### Segments
| Segment | Sales | Share |
|---|---:|---:|
| Consumer | $1,161,401 | 50.6% |
| Corporate | $706,146 | 30.7% |
| Home Office | $429,653 | 18.7% |

## 🔍 Key Findings

1. **The discount cliff is real and steep.** Margin is +29.5% at 0% discount, already negative at 21-30% (−10.0%), and −119% at 51%+. The share of loss-making lines jumps from 0% to 91.6% across that boundary.
2. **The margin hides the losses.** 1,871 lines (18.7%) lose $156,131, cutting $442,528 of gross profit to $286,397 net.
3. **Furniture sells but barely earns** (2.5% margin on $742k) while Technology earns 17.4% on more sales.
4. **Region is a margin story, not a volume story**: West $108k at 14.9%, Central $40k at 7.9%.
5. **Sub-category extremes are wide**: Tables −$17,725; Copiers +$55,618 at a 37.2% margin.
6. **Consumer is half the business** (50.6% of sales).

## 💼 Business Recommendations

1. Put a discount guardrail in place: no line above 20% discount without approval; that single rule targets the entire negative band.
2. Review the Furniture pricing and freight costs before promoting it again.
3. Investigate Tables and Bookcases as candidates for delisting or repricing.
4. Use segment mix for targeting (Consumer is half the volume) but judge segments on margin, not sales.
5. Open `Superstore.twbx` in Tableau Desktop to review the interactive dashboard; regenerate the workbook from validated snippets rather than hand-editing XML.

## 🚀 Installation

```powershell
cd D:\Projects\Data_Analyst\07_Tableau_Dashboards\27_Superstore_Analytics_Dashboard
python -m pip install --user -r requirements.txt
```

## ▶️ Usage

```powershell
# Full pipeline: analysis -> charts -> TWB content validation -> .twbx packaging
python run_analysis.py

# Test suite (24 checks: dataset pins, TWB structure, Tableau validators)
python -m pytest tests -q

# Project content validator (TWB <-> CSV contract)
python -m src.twb_validator

# Tableau's own validators (toolkit)
python D:\Toolkit\DataSkills\tableau-dashboards\skill\tableau-dashboard-creator\scripts\validate_twb.py "Tableau\Superstore.twb"
python D:\Toolkit\DataSkills\tableau-dashboards\skill\tableau-dashboard-creator\scripts\validate_twb_xsd.py "Tableau\Superstore.twb"

# Notebook (already executed in-repo)
python -m jupyter nbconvert --to notebook --execute --inplace "notebooks/superstore_analysis.ipynb"
```

## ✅ Validation

| Gate | Result |
|---|---|
| Tableau semantic validator (toolkit) | ✓ 8/8 checks passed |
| Official Tableau 2026.1 XSD | ✓ at the documented 2025.x criterion — only the known `explain-data` note |
| Project content validator (`src.twb_validator`) | ✓ 21 CSV columns declared 4×, 5 worksheets, all zones resolve |
| `python -m pytest tests -q` | ✓ **24 passed** |
| `python run_analysis.py` | ✓ complete — 8 charts, 7 processed files, packaged `.twbx`, 1 summary |
| Notebook execution | ✓ 20 cells, 11 code cells, 0 errors, 2 figures |
| Opened in Tableau Desktop | ✗ **not verified** — Tableau is not installed in this environment |

Pinned totals (any drift fails the suite): 9,994 lines · 5,009 orders · 793 customers · $2,297,200.8603 sales · $286,397.0217 profit · margin 0.12467217240315605 · avg discount 0.1562027216329798 · 1,871 loss lines (−$156,131.2857) · 48 months (2014-01 → 2017-12).

## 📚 What I Learned

- **Assemble from validated snippets, then prove it with the real schema.** Starting from toolkit snippets and iterating against Tableau's official XSD caught every structural bug (zone ordering, duplicate UUIDs, window child order) before a human ever opened the file.
- **Tableau's XML is strict about order**: `zone-style` must be a zone's last child, `simple-id` must be the last window child, and dashboard windows need an `<active>` element.
- **The head of a file is not its range.** The first rows said 2016; the true span is 2014–2017. Pin min/max.
- **A missing tool is a scope boundary, not a blocker**: without Tableau Desktop the deliverable is honest only if the validation table says exactly what was and wasn't verified.
- **Discount is the profit lever** in this dataset: the margin sign flips between the 11-20% and 21-30% bands.

## 📖 References

- [Superstore extract (Hugging Face mirror)](https://huggingface.co/datasets/An-j96/SuperstoreData)
- [Tableau workbook file format (TWB is XML)](https://help.tableau.com/current/pro/desktop/en-us/save_savework_packagedworkbooks.htm)
- [Tableau 2026.1 workbook XSD (shipped with the toolkit)](D:\Toolkit\DataSkills\tableau-dashboards\skill\tableau-dashboard-creator\references\xsd\twb_2026.1.0.xsd)

---

*Project 27 of 50 · Data Analyst Portfolio · Category 07: Tableau Dashboards (1/3)*
