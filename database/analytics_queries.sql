USE DataQualityDB;
GO

-- 1. Datasets with the highest issue counts (GROUP BY, HAVING, ORDER BY).
SELECT d.dataset_name, SUM(pr.total_issues) AS total_issue_occurrences
FROM dbo.datasets AS d
INNER JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
GROUP BY d.dataset_name
HAVING SUM(pr.total_issues) > 0
ORDER BY total_issue_occurrences DESC;

-- 2. Most frequent quality issue types.
SELECT issue_type, SUM(issue_count) AS occurrence_count, COUNT(DISTINCT run_id) AS affected_runs
FROM dbo.detected_issues
GROUP BY issue_type
ORDER BY occurrence_count DESC;

-- 3. Average quality score by dataset, with a readable quality band (CASE WHEN).
SELECT
    d.dataset_name,
    CAST(AVG(pr.overall_score) AS DECIMAL(5,2)) AS average_score,
    CASE
        WHEN AVG(pr.overall_score) >= 95 THEN 'Excellent'
        WHEN AVG(pr.overall_score) >= 85 THEN 'Good'
        WHEN AVG(pr.overall_score) >= 70 THEN 'Needs attention'
        ELSE 'Poor'
    END AS quality_band
FROM dbo.datasets AS d
INNER JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
WHERE pr.completed_at IS NOT NULL
GROUP BY d.dataset_name
ORDER BY average_score DESC;

-- 4. Most problematic columns, retaining datasets with no detected issues (LEFT JOIN).
SELECT d.dataset_name, COALESCE(di.column_name, 'No issues') AS column_name,
       COALESCE(SUM(di.issue_count), 0) AS issue_count
FROM dbo.datasets AS d
LEFT JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
LEFT JOIN dbo.detected_issues AS di ON pr.run_id = di.run_id
GROUP BY d.dataset_name, di.column_name
ORDER BY issue_count DESC;

-- 5. Analysis count during the last 30 days.
SELECT COUNT(*) AS analyses_last_30_days
FROM dbo.profiling_runs
WHERE completed_at >= DATEADD(DAY, -30, GETDATE());

-- 6. Latest completed analysis for every dataset (correlated subquery).
SELECT d.dataset_name, pr.completed_at, pr.overall_score, pr.total_issues
FROM dbo.datasets AS d
INNER JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
WHERE pr.run_id =
(
    SELECT TOP (1) newer.run_id
    FROM dbo.profiling_runs AS newer
    WHERE newer.dataset_id = d.dataset_id AND newer.completed_at IS NOT NULL
    ORDER BY newer.completed_at DESC, newer.run_id DESC
)
ORDER BY pr.completed_at DESC;

-- 7. Current score compared with the previous score (CTE and LAG window function).
WITH score_history AS
(
    SELECT
        d.dataset_name,
        pr.run_id,
        pr.completed_at,
        pr.overall_score AS current_score,
        LAG(pr.overall_score) OVER
            (PARTITION BY d.dataset_id ORDER BY pr.completed_at, pr.run_id) AS previous_score
    FROM dbo.datasets AS d
    INNER JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
    WHERE pr.completed_at IS NOT NULL
),
latest_comparison AS
(
    SELECT *, ROW_NUMBER() OVER
        (PARTITION BY dataset_name ORDER BY completed_at DESC, run_id DESC) AS row_num
    FROM score_history
)
SELECT dataset_name, current_score, previous_score,
       current_score - previous_score AS score_difference
FROM latest_comparison
WHERE row_num = 1
ORDER BY dataset_name;

-- 8. Full quality trend, oldest to newest.
SELECT dataset_name, completed_at, current_score, previous_score, score_difference
FROM dbo.vw_quality_score_trend
ORDER BY dataset_name, completed_at, run_id;
GO

