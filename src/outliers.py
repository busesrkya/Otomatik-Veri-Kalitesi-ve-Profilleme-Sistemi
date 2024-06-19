from typing import Any

import pandas as pd


def detect_iqr_outliers(
    df: pd.DataFrame, excluded_columns: set[str] | None = None
) -> list[dict[str, Any]]:
    excluded = excluded_columns or {"customer_id"}
    issues: list[dict[str, Any]] = []
    for column in df.select_dtypes(include="number").columns:
        if column in excluded or column.lower().endswith("_id"):
            continue
        values = pd.to_numeric(df[column], errors="coerce").dropna()
        if values.empty:
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        count = int(((values < lower) | (values > upper)).sum())
        issues.append(
            {
                "column_name": column,
                "issue_type": "potential_outlier",
                "issue_count": count,
                "description": f"Value is outside IQR bounds [{lower:.2f}, {upper:.2f}].",
            }
        )
    return issues

