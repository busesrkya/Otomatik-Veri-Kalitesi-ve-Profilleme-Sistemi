import unittest

import numpy as np
import pandas as pd

from src.analysis import analyze_dataframe
from src.outliers import detect_iqr_outliers
from src.profiler import profile_dataframe
from src.quality_score import calculate_overall_score
from src.validators import run_validations


class CoreAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.df = pd.DataFrame(
            {
                "customer_id": [1, 2, 3, 3],
                "email": ["a@example.com", "bad", None, None],
                "age": [30, -1, 40, 40],
                "city": ["Ankara", " ", "Izmir", "Izmir"],
                "registration_date": ["2024-01-01", "bad-date", "2024-02-01", "2024-02-01"],
                "total_spent": [100.0, -5.0, 200.0, 200.0],
            }
        )

    def test_profile_counts_rows_columns_and_missing(self) -> None:
        profile = profile_dataframe(self.df)
        self.assertEqual(profile["row_count"], 4)
        self.assertEqual(profile["column_count"], 6)
        self.assertEqual(profile["columns"]["email"]["missing_count"], 2)

    def test_analysis_produces_explainable_score(self) -> None:
        result = analyze_dataframe(self.df)
        expected = calculate_overall_score(result["metrics"])
        self.assertEqual(result["overall_score"], expected)
        self.assertGreater(result["total_issues"], 0)

    def test_score_uses_documented_weights(self) -> None:
        score = calculate_overall_score(
            {"completeness": 90.0, "validity": 80.0, "uniqueness": 70.0}
        )
        self.assertEqual(score, 82.0)

    def test_validation_detects_each_invalid_sample(self) -> None:
        issues, checked, invalid = run_validations(self.df)
        counts = {item["issue_type"]: item["issue_count"] for item in issues}
        self.assertEqual(counts["invalid_email"], 1)
        self.assertEqual(counts["invalid_age"], 1)
        self.assertEqual(counts["invalid_spending"], 1)
        self.assertEqual(counts["blank_city"], 1)
        self.assertEqual(counts["invalid_date"], 1)
        self.assertEqual(invalid, 5)
        self.assertGreater(checked, invalid)

    def test_identifier_is_excluded_from_outliers(self) -> None:
        df = pd.DataFrame({"customer_id": [1, 2, 9999], "value": [10, 11, 500]})
        issues = detect_iqr_outliers(df)
        self.assertNotIn("customer_id", [item["column_name"] for item in issues])

    def test_empty_numeric_statistics_are_safe(self) -> None:
        profile = profile_dataframe(pd.DataFrame({"value": [np.nan]}))
        self.assertIsNone(profile["columns"]["value"]["numeric_statistics"]["mean"])


if __name__ == "__main__":
    unittest.main()
