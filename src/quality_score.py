from typing import Any

import pandas as pd


def calculate_completeness(df: pd.DataFrame) -> float:
    if df.empty or len(df.columns) == 0:
        return 0.0
    present = df.notna()
    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        present[column] = present[column] & df[column].astype("string").str.strip().ne("")
    return round(float(present.to_numpy().sum() / df.size * 100), 2)


def calculate_uniqueness(df: pd.DataFrame) -> float:
    if df.empty:
        return 0.0
    return round((len(df) - int(df.duplicated().sum())) / len(df) * 100, 2)


def calculate_validity(total_checked: int, total_invalid: int) -> float:
    if total_checked == 0:
        return 100.0
    return round(max(0.0, (total_checked - total_invalid) / total_checked * 100), 2)


def calculate_metrics(
    df: pd.DataFrame, total_checked: int, total_invalid: int
) -> dict[str, float]:
    return {
        "completeness": calculate_completeness(df),
        "validity": calculate_validity(total_checked, total_invalid),
        "uniqueness": calculate_uniqueness(df),
    }


def calculate_overall_score(metrics: dict[str, float]) -> float:
    score = (
        0.40 * metrics["completeness"]
        + 0.40 * metrics["validity"]
        + 0.20 * metrics["uniqueness"]
    )
    return round(score, 2)

