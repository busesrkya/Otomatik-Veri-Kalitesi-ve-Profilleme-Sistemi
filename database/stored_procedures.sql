USE DataQualityDB;
GO

CREATE OR ALTER PROCEDURE dbo.usp_GetDatasetQualityHistory
    @DatasetId INT,
    @TopN INT = 50
AS
BEGIN
    SET NOCOUNT ON;

    IF @TopN < 1 SET @TopN = 50;

    SELECT TOP (@TopN)
        run_id,
        completed_at,
        current_score,
        previous_score,
        score_difference
    FROM dbo.vw_quality_score_trend
    WHERE dataset_id = @DatasetId
    ORDER BY completed_at DESC, run_id DESC;
END;
GO

CREATE OR ALTER PROCEDURE dbo.usp_GetLatestRunDetails
    @DatasetId INT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @RunId BIGINT =
    (
        SELECT TOP (1) run_id
        FROM dbo.profiling_runs
        WHERE dataset_id = @DatasetId AND completed_at IS NOT NULL
        ORDER BY completed_at DESC, run_id DESC
    );

    SELECT metric_name, metric_value
    FROM dbo.quality_metrics
    WHERE run_id = @RunId
    ORDER BY metric_name;

    SELECT column_name, issue_type, issue_count, description
    FROM dbo.detected_issues
    WHERE run_id = @RunId
    ORDER BY issue_count DESC, column_name;
END;
GO

