"""Data loading for the HR Analytics Dashboard project.

Loads the IBM HR Employee Attrition extract (1,470 rows x 35 columns) that
feeds the Power BI semantic model, plus small derived frames used by the
analysis and validation steps.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "Dataset" / "raw" / "ibm_hr_attrition.csv"

NUMERIC_COLUMNS = [
    "Age", "DailyRate", "DistanceFromHome", "Education", "EmployeeNumber",
    "EnvironmentSatisfaction", "HourlyRate", "JobInvolvement", "JobLevel",
    "JobSatisfaction", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked",
    "PercentSalaryHike", "PerformanceRating", "RelationshipSatisfaction",
    "StockOptionLevel", "TotalWorkingYears", "TrainingTimesLastYear",
    "WorkLifeBalance", "YearsAtCompany", "YearsInCurrentRole",
    "YearsSinceLastPromotion", "YearsWithCurrManager",
]

# Constant in every row of the extract; dropped from the semantic model.
CONSTANT_COLUMNS = ["EmployeeCount", "Over18", "StandardHours"]


def load_employees(path: Path | str = DATA_PATH) -> pd.DataFrame:
    """Load the attrition extract and apply analysis-ready typing.

    Returns
    -------
    pandas.DataFrame
        1,470 rows x 35 columns with numeric measures typed and a derived
        ``left`` flag (1 = Attrition == "Yes").
    """
    df = pd.read_csv(path, encoding="utf-8")
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col])
    df["left"] = (df["Attrition"] == "Yes").astype(int)
    return df


def summarise_dimensions(df: pd.DataFrame) -> dict[str, int]:
    """Cardinality snapshot of the model's dimensions."""
    return {
        "rows": int(len(df)),
        "departments": int(df["Department"].nunique()),
        "job_roles": int(df["JobRole"].nunique()),
        "education_fields": int(df["EducationField"].nunique()),
        "employees": int(df["EmployeeNumber"].nunique()),
        "leavers": int(df["left"].sum()),
    }
