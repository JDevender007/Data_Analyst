"""Project 05 - clean and enrich the Brazilian parliamentary expense data.

Input : Dataset/expenses_raw.csv (UTF-8, Portuguese columns)
Output: Dataset/cleaned_expenses.csv, Dataset/data_quality_summary.txt

Rules:
- Exact duplicate rows removed (same id and all values).
- Negative amounts are kept: they are refunds/adjustments (they net out).
- Missing supplier CNPJ kept as "Not informed" (90,513 rows).
- Expense types mapped to short English categories by documented keywords.

Run: python Python/01_prepare_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "expenses_raw.csv"
OUT = ROOT / "Dataset" / "cleaned_expenses.csv"
SUMMARY = ROOT / "Dataset" / "data_quality_summary.txt"

CATEGORY_RULES = [
    ("COMBUST", "Fuel"),
    ("PASSAGEM A", "Air travel"),
    ("MANUTEN", "Office support"),
    ("TAXI", "Taxi / Tolls / Parking"),
    ("TÁXI", "Taxi / Tolls / Parking"),
    ("PED", "Taxi / Tolls / Parking"),  # PEDÁGIO
    ("DIVULGA", "Publicity"),
    ("ALIMENTA", "Food"),
    ("TELEFONIA", "Telecom"),
    ("LOCA", "Vehicle rental"),
    ("FRETAMENTO", "Vehicle rental"),
    ("HOSPEDAGEM", "Lodging"),
    ("TERRESTRES", "Ground travel"),
    ("SEGURAN", "Security"),
]


def category(expense_type: str) -> str:
    t = str(expense_type).upper()
    for key, label in CATEGORY_RULES:
        if key in t:
            return label
    return "Other"


def main() -> None:
    df = pd.read_csv(RAW, encoding="utf-8")
    lines = [f"raw shape: {df.shape[0]:,} rows x {df.shape[1]} columns"]

    before = len(df)
    df = df.drop_duplicates()
    lines.append(f"exact duplicate rows removed: {before - len(df):,}")

    df = df.rename(columns={
        "id": "expense_id", "nome": "deputy", "siglaPartido": "party",
        "siglaUf": "state", "ano": "year", "mes": "month",
        "tipoDespesa": "expense_type", "valorDocumento": "amount",
        "nomeFornecedor": "supplier", "cnpjCpfFornecedor": "supplier_doc",
    })
    df["expense_type"] = df["expense_type"].str.strip()
    df["supplier"] = df["supplier"].str.strip()
    df["supplier_doc"] = df["supplier_doc"].fillna("Not informed").astype(str).str.replace(r"\.0$", "", regex=True)
    df["expense_category"] = df["expense_type"].map(category)
    df["year_month"] = df["year"].astype(str) + "-" + df["month"].astype(str).str.zfill(2)
    df["amount"] = df["amount"].round(2)

    negatives = int((df["amount"] < 0).sum())
    lines += [
        f"clean rows: {len(df):,}",
        f"negative amounts kept (refunds/adjustments): {negatives}",
        f"missing supplier documents: {int((df['supplier_doc'] == 'Not informed').sum()):,}",
        f"period: {df['year_month'].min()} -> {df['year_month'].max()}",
        f"total amount: R$ {df['amount'].sum():,.2f}",
        f"deputies: {df['deputy'].nunique()} | parties: {df['party'].nunique()} | states: {df['state'].nunique()} | suppliers: {df['supplier'].nunique()}",
        f"expense categories: {df['expense_category'].value_counts().to_dict()}",
        f"expense types: {df['expense_type'].nunique()}",
    ]
    df.to_csv(OUT, index=False)
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved: {OUT}")


if __name__ == "__main__":
    main()
