USE DataQualityDB;
GO

CREATE OR ALTER VIEW dbo.vw_latest_dataset_quality
AS
WITH ranked_runs AS
(
    SELECT
        pr.run_id,
        pr.dataset_id,
        pr.completed_at,
        pr.overall_score,
        pr.total_issues,
        ROW_NUMBER() OVER
            (PARTITION BY pr.dataset_id ORDER BY pr.completed_at DESC, pr.run_id DESC) AS run_rank
    FROM dbo.profiling_runs AS pr
    WHERE pr.completed_at IS NOT NULL
)
SELECT
    d.dataset_id,
    d.dataset_name,
    d.source_type,
    d.row_count,
    d.column_count,
    rr.run_id,
    rr.completed_at,
    rr.overall_score,
    rr.total_issues
FROM dbo.datasets AS d
LEFT JOIN ranked_runs AS rr
    ON d.dataset_id = rr.dataset_id AND rr.run_rank = 1;
GO

CREATE OR ALTER VIEW dbo.vw_quality_score_trend
AS
SELECT
    d.dataset_id,
    d.dataset_name,
    pr.run_id,
    pr.completed_at,
    pr.overall_score AS current_score,
    LAG(pr.overall_score) OVER
        (PARTITION BY d.dataset_id ORDER BY pr.completed_at, pr.run_id) AS previous_score,
    pr.overall_score - LAG(pr.overall_score) OVER
        (PARTITION BY d.dataset_id ORDER BY pr.completed_at, pr.run_id) AS score_difference
FROM dbo.datasets AS d
INNER JOIN dbo.profiling_runs AS pr ON d.dataset_id = pr.dataset_id
WHERE pr.completed_at IS NOT NULL;
GO

