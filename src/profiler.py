from typing import Any

import pandas as pd


def basic_profile(df: pd.DataFrame) -> dict[str, Any]:
    return {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "column_names": df.columns.tolist(),
        "data_types": {name: str(dtype) for name, dtype in df.dtypes.items()},
        "duplicate_row_count": int(df.duplicated().sum()),
    }


def profile_column(series: pd.Series) -> dict[str, Any]:
    missing_count = int(series.isna().sum())
    result: dict[str, Any] = {
        "missing_count": missing_count,
        "missing_percentage": round(missing_count / len(series) * 100, 2) if len(series) else 0.0,
        "unique_count": int(series.nunique(dropna=True)),
    }
    if pd.api.types.is_numeric_dtype(series):
        clean = series.dropna()
        result["numeric_statistics"] = {
            "min": _safe_number(clean.min()),
            "max": _safe_number(clean.max()),
            "mean": _safe_number(clean.mean()),
            "median": _safe_number(clean.median()),
            "standard_deviation": _safe_number(clean.std()),
        }
    else:
        frequencies = series.dropna().astype(str).value_counts().head(5)
        result["most_frequent_values"] = {
            str(value): int(count) for value, count in frequencies.items()
        }
    return result


def profile_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    profile = basic_profile(df)
    profile["columns"] = {name: profile_column(df[name]) for name in df.columns}
    return profile


def _safe_number(value: Any) -> float | None:
    return None if pd.isna(value) else round(float(value), 4)

