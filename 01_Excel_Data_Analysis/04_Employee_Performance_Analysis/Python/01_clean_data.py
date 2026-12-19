"""Project 04 - clean and enrich the Absenteeism at Work dataset.

Input : Dataset/Absenteeism_at_work.csv  (UCI ID 445, ';' separated)
Output: Dataset/cleaned_absenteeism.csv
        Dataset/data_quality_summary.txt

Mappings follow the official UCI attribute documentation.
Run: python Python/01_clean_data.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Dataset" / "Absenteeism_at_work.csv"
OUT = ROOT / "Dataset" / "cleaned_absenteeism.csv"
SUMMARY = ROOT / "Dataset" / "data_quality_summary.txt"

ICD_GROUPS = {
    1: "Infectious diseases", 2: "Neoplasms", 3: "Blood disorders", 4: "Endocrine disorders",
    5: "Mental disorders", 6: "Nervous system", 7: "Eye diseases", 8: "Ear diseases",
    9: "Circulatory system", 10: "Respiratory system", 11: "Digestive system",
    12: "Skin diseases", 13: "Musculoskeletal", 14: "Genitourinary", 15: "Pregnancy",
    16: "Perinatal conditions", 17: "Congenital anomalies", 18: "Symptoms / abnormal findings",
    19: "Injury and poisoning", 20: "External causes", 21: "Health-service factors",
    22: "Patient follow-up", 23: "Medical consultation", 24: "Blood donation",
    25: "Laboratory examination", 26: "Unjustified absence", 27: "Physiotherapy",
    28: "Dental consultation",
}

EDUCATION = {1: "High school", 2: "Graduate", 3: "Postgraduate", 4: "Master/Doctor"}
DAYS = {2: "Monday", 3: "Tuesday", 4: "Wednesday", 5: "Thursday", 6: "Friday"}


def month_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Spring"
    if month in (6, 7, 8):
        return "Summer"
    if month in (9, 10, 11):
        return "Autumn"
    return "Unknown"


def bmi_class(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def main() -> None:
    df = pd.read_csv(RAW, sep=";")
    df.columns = [c.strip() for c in df.columns]

    before = df.shape
    df = df.drop_duplicates()

    df = df.rename(columns={
        "ID": "employee_id",
        "Reason for absence": "reason_code",
        "Month of absence": "month",
        "Day of the week": "day_code",
        "Seasons": "uci_season_code",
        "Transportation expense": "transport_expense",
        "Distance from Residence to Work": "distance_km",
        "Service time": "service_years",
        "Age": "age",
        "Work load Average/day": "workload_avg",
        "Hit target": "hit_target",
        "Disciplinary failure": "disciplinary_failure",
        "Education": "education_code",
        "Son": "children",
        "Social drinker": "social_drinker",
        "Social smoker": "social_smoker",
        "Pet": "pets",
        "Weight": "weight_kg",
        "Height": "height_cm",
        "Body mass index": "bmi",
        "Absenteeism time in hours": "absence_hours",
    })

    # documented missing codes
    missing_month = int((df["month"] == 0).sum())
    # bare month names: never parsed as dates by Excel, pivots sorted by hours instead
    df["month_label"] = df["month"].map(
        lambda m: pd.Timestamp(2024, int(m), 1).strftime("%b") if m else "Unknown")

    # reason: 0 = not specified
    df["reason_label"] = df["reason_code"].map(ICD_GROUPS).fillna("Not specified")
    df["reason_group"] = "Medical"
    df.loc[df["reason_code"].between(22, 25) | df["reason_code"].isin([27, 28]), "reason_group"] = "Administrative"
    df.loc[df["reason_code"] == 26, "reason_group"] = "Unjustified"
    df.loc[df["reason_code"] == 0, "reason_group"] = "Not specified"

    df["day_name"] = df["day_code"].map(DAYS)
    df["education_label"] = df["education_code"].map(EDUCATION)
    df["season"] = df["month"].map(month_season)

    # data-quality cross-check: does the UCI season code agree with the month-derived season?
    code_map = df.groupby("uci_season_code")["season"].agg(lambda s: s.mode().iat[0])

    df["age_group"] = pd.cut(df["age"], bins=[26, 35, 45, 58], labels=["27-35", "36-45", "46-58"]).astype(str)
    df["bmi_class"] = df["bmi"].map(bmi_class)
    df["hit_target_band"] = pd.cut(df["hit_target"], bins=[80, 90, 95, 100],
                                  labels=["81-90", "91-95", "96-100"]).astype(str)
    df["disciplinary_label"] = df["disciplinary_failure"].map({0: "No", 1: "Yes"})

    df = df.drop(columns=["month"]).rename(columns={"month_label": "month"})

    lines = [
        f"raw shape: {before[0]:,} rows x {before[1]} columns",
        f"duplicates dropped: {before[0] - df.shape[0]}",
        f"employees: {df['employee_id'].nunique()}",
        f"absence records: {len(df)}",
        f"total absence hours: {df['absence_hours'].sum()}",
        f"records with unknown month (dropped from month views): {missing_month}",
        f"records with unspecified reason: {int((df['reason_code'] == 0).sum())}",
        f"disciplinary failures: {int(df['disciplinary_failure'].sum())}",
        "UCI season code -> month-derived season: " + ", ".join(f"{k}={v}" for k, v in code_map.items()),
        "columns: " + ", ".join(df.columns),
    ]
    df.to_csv(OUT, index=False)
    SUMMARY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved: {OUT}")


if __name__ == "__main__":
    main()
