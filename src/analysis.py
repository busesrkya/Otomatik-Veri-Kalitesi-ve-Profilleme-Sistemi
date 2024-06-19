from pathlib import Path
from typing import Any

import pandas as pd

from src.outliers import detect_iqr_outliers
from src.profiler import profile_dataframe
from src.quality_score import calculate_metrics, calculate_overall_score
from src.validators import run_validations


def read_csv(csv_path: str | Path) -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    try:
        df = pd.read_csv(path)
    except (pd.errors.ParserError, UnicodeDecodeError, OSError) as exc:
        raise ValueError(f"CSV file could not be read: {exc}") from exc
    if df.empty:
        raise ValueError("The CSV file is empty.")
    return df


def analyze_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    if df.empty:
        raise ValueError("The dataset is empty.")
    profile = profile_dataframe(df)
    validation_issues, checked, invalid = run_validations(df)
    missing_issues = [
        {
            "column_name": column,
            "issue_type": "missing_value",
            "issue_count": int(df[column].isna().sum()),
            "description": "Column contains missing values.",
        }
        for column in df.columns
    ]
    duplicate_count = int(df.duplicated().sum())
    duplicate_issue = {
        "column_name": "ALL_COLUMNS",
        "issue_type": "duplicate_row",
        "issue_count": duplicate_count,
        "description": "Rows are exact duplicates across all columns.",
    }
    outlier_issues = detect_iqr_outliers(df)
    issues = missing_issues + [duplicate_issue] + validation_issues + outlier_issues
    metrics = calculate_metrics(df, checked, invalid)
    return {
        "profile": profile,
        "metrics": metrics,
        "overall_score": calculate_overall_score(metrics),
        "issues": issues,
        "total_issues": sum(item["issue_count"] for item in issues),
    }

