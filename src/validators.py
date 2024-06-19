import re
from typing import Any

import pandas as pd

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _issue(column: str, issue_type: str, count: int, description: str) -> dict[str, Any]:
    return {
        "column_name": column,
        "issue_type": issue_type,
        "issue_count": int(count),
        "description": description,
    }


def validate_email(series: pd.Series) -> tuple[dict[str, Any], int]:
    checked = series.notna()
    values = series.loc[checked].astype(str).str.strip()
    invalid = ~values.str.match(EMAIL_PATTERN)
    return _issue("email", "invalid_email", int(invalid.sum()), "Email does not match the expected format."), int(checked.sum())


def validate_age(series: pd.Series) -> tuple[dict[str, Any], int]:
    checked = series.notna()
    numeric = pd.to_numeric(series.loc[checked], errors="coerce")
    invalid = numeric.isna() | ~numeric.between(0, 120)
    return _issue("age", "invalid_age", int(invalid.sum()), "Age is not numeric or outside 0-120."), int(checked.sum())


def validate_spending(series: pd.Series) -> tuple[dict[str, Any], int]:
    checked = series.notna()
    numeric = pd.to_numeric(series.loc[checked], errors="coerce")
    invalid = numeric.isna() | (numeric < 0)
    return _issue("total_spent", "invalid_spending", int(invalid.sum()), "Spending is not numeric or is negative."), int(checked.sum())


def validate_city(series: pd.Series) -> tuple[dict[str, Any], int]:
    checked = series.notna()
    invalid = series.loc[checked].astype(str).str.strip().eq("")
    return _issue("city", "blank_city", int(invalid.sum()), "City is empty or contains only whitespace."), int(checked.sum())


def validate_registration_date(series: pd.Series) -> tuple[dict[str, Any], int]:
    checked = series.notna()
    parsed = pd.to_datetime(series.loc[checked], format="%Y-%m-%d", errors="coerce")
    invalid = parsed.isna()
    return _issue("registration_date", "invalid_date", int(invalid.sum()), "Date cannot be parsed as YYYY-MM-DD."), int(checked.sum())


VALIDATORS = {
    "email": validate_email,
    "age": validate_age,
    "total_spent": validate_spending,
    "city": validate_city,
    "registration_date": validate_registration_date,
}


def run_validations(df: pd.DataFrame) -> tuple[list[dict[str, Any]], int, int]:
    issues: list[dict[str, Any]] = []
    total_checked = 0
    total_invalid = 0
    for column, validator in VALIDATORS.items():
        if column not in df.columns:
            continue
        issue, checked = validator(df[column])
        issues.append(issue)
        total_checked += checked
        total_invalid += issue["issue_count"]
    return issues, total_checked, total_invalid

