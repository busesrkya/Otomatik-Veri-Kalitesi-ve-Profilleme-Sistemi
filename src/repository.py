from typing import Any

import pyodbc


class QualityRepository:
    def __init__(self, connection: pyodbc.Connection):
        self.connection = connection

    def get_or_create_dataset(
        self, dataset_name: str, row_count: int, column_count: int, source_type: str = "CSV"
    ) -> int:
        cursor = self.connection.cursor()
        row = cursor.execute(
            "SELECT dataset_id FROM dbo.datasets WHERE dataset_name = ? AND source_type = ?",
            dataset_name, source_type,
        ).fetchone()
        if row:
            cursor.execute(
                "UPDATE dbo.datasets SET row_count = ?, column_count = ? WHERE dataset_id = ?",
                row_count, column_count, row[0],
            )
            return int(row[0])
        cursor.execute(
            """INSERT INTO dbo.datasets (dataset_name, source_type, row_count, column_count)
               OUTPUT INSERTED.dataset_id VALUES (?, ?, ?, ?)""",
            dataset_name, source_type, row_count, column_count,
        )
        return int(cursor.fetchone()[0])

    def get_latest_score(self, dataset_id: int) -> float | None:
        row = self.connection.cursor().execute(
            """SELECT TOP (1) overall_score FROM dbo.profiling_runs
               WHERE dataset_id = ? AND completed_at IS NOT NULL ORDER BY completed_at DESC, run_id DESC""",
            dataset_id,
        ).fetchone()
        return float(row[0]) if row and row[0] is not None else None

    def save_analysis(
        self,
        dataset_name: str,
        row_count: int,
        column_count: int,
        overall_score: float,
        metrics: dict[str, float],
        issues: list[dict[str, Any]],
    ) -> tuple[int, float | None]:
        try:
            dataset_id = self.get_or_create_dataset(dataset_name, row_count, column_count)
            previous_score = self.get_latest_score(dataset_id)
            total_issues = sum(item["issue_count"] for item in issues)
            cursor = self.connection.cursor()
            cursor.execute(
                """INSERT INTO dbo.profiling_runs (dataset_id, started_at, completed_at, overall_score, total_issues)
                   OUTPUT INSERTED.run_id VALUES (?, GETDATE(), GETDATE(), ?, ?)""",
                dataset_id, overall_score, total_issues,
            )
            run_id = int(cursor.fetchone()[0])
            cursor.executemany(
                "INSERT INTO dbo.quality_metrics (run_id, metric_name, metric_value) VALUES (?, ?, ?)",
                [(run_id, name, value) for name, value in metrics.items()],
            )
            nonzero_issues = [item for item in issues if item["issue_count"] > 0]
            if nonzero_issues:
                cursor.executemany(
                    """INSERT INTO dbo.detected_issues
                       (run_id, column_name, issue_type, issue_count, description)
                       VALUES (?, ?, ?, ?, ?)""",
                    [
                        (run_id, item["column_name"], item["issue_type"], item["issue_count"], item["description"])
                        for item in nonzero_issues
                    ],
                )
            self.connection.commit()
            return run_id, previous_score
        except pyodbc.Error as exc:
            self.connection.rollback()
            raise RuntimeError("The database transaction failed and was rolled back.") from exc

