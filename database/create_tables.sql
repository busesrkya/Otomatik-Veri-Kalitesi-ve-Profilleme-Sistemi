USE DataQualityDB;
GO

IF OBJECT_ID(N'dbo.datasets', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.datasets
    (
        dataset_id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_datasets PRIMARY KEY,
        dataset_name NVARCHAR(255) NOT NULL,
        source_type NVARCHAR(50) NOT NULL CONSTRAINT DF_datasets_source_type DEFAULT N'CSV',
        row_count INT NOT NULL,
        column_count INT NOT NULL,
        created_at DATETIME2(0) NOT NULL CONSTRAINT DF_datasets_created_at DEFAULT GETDATE(),
        CONSTRAINT UQ_datasets_name_source UNIQUE (dataset_name, source_type),
        CONSTRAINT CK_datasets_counts CHECK (row_count >= 0 AND column_count >= 0)
    );
END;
GO

IF OBJECT_ID(N'dbo.profiling_runs', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.profiling_runs
    (
        run_id BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_profiling_runs PRIMARY KEY,
        dataset_id INT NOT NULL,
        started_at DATETIME2(0) NOT NULL CONSTRAINT DF_profiling_runs_started_at DEFAULT GETDATE(),
        completed_at DATETIME2(0) NULL,
        overall_score DECIMAL(5,2) NULL,
        total_issues INT NOT NULL CONSTRAINT DF_profiling_runs_total_issues DEFAULT 0,
        CONSTRAINT FK_profiling_runs_datasets FOREIGN KEY (dataset_id)
            REFERENCES dbo.datasets(dataset_id),
        CONSTRAINT CK_profiling_runs_score CHECK (overall_score IS NULL OR overall_score BETWEEN 0 AND 100),
        CONSTRAINT CK_profiling_runs_issues CHECK (total_issues >= 0)
    );
END;
GO

IF OBJECT_ID(N'dbo.quality_metrics', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.quality_metrics
    (
        metric_id BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_quality_metrics PRIMARY KEY,
        run_id BIGINT NOT NULL,
        metric_name NVARCHAR(100) NOT NULL,
        metric_value DECIMAL(7,2) NOT NULL,
        CONSTRAINT FK_quality_metrics_runs FOREIGN KEY (run_id)
            REFERENCES dbo.profiling_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT UQ_quality_metrics_run_name UNIQUE (run_id, metric_name),
        CONSTRAINT CK_quality_metrics_value CHECK (metric_value BETWEEN 0 AND 100)
    );
END;
GO

IF OBJECT_ID(N'dbo.detected_issues', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.detected_issues
    (
        issue_id BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_detected_issues PRIMARY KEY,
        run_id BIGINT NOT NULL,
        column_name NVARCHAR(255) NOT NULL,
        issue_type NVARCHAR(100) NOT NULL,
        issue_count INT NOT NULL,
        description NVARCHAR(500) NULL,
        CONSTRAINT FK_detected_issues_runs FOREIGN KEY (run_id)
            REFERENCES dbo.profiling_runs(run_id) ON DELETE CASCADE,
        CONSTRAINT CK_detected_issues_count CHECK (issue_count > 0)
    );
END;
GO

IF OBJECT_ID(N'dbo.validation_rules', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.validation_rules
    (
        rule_id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_validation_rules PRIMARY KEY,
        rule_name NVARCHAR(150) NOT NULL CONSTRAINT UQ_validation_rules_name UNIQUE,
        target_column NVARCHAR(255) NOT NULL,
        rule_type NVARCHAR(100) NOT NULL,
        description NVARCHAR(500) NOT NULL,
        is_active BIT NOT NULL CONSTRAINT DF_validation_rules_active DEFAULT 1
    );
END;
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_profiling_runs_dataset_completed' AND object_id = OBJECT_ID(N'dbo.profiling_runs'))
    CREATE INDEX IX_profiling_runs_dataset_completed
        ON dbo.profiling_runs(dataset_id, completed_at DESC)
        INCLUDE (overall_score, total_issues);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_detected_issues_run' AND object_id = OBJECT_ID(N'dbo.detected_issues'))
    CREATE INDEX IX_detected_issues_run ON dbo.detected_issues(run_id)
        INCLUDE (column_name, issue_type, issue_count);
GO

IF NOT EXISTS (SELECT 1 FROM dbo.validation_rules)
BEGIN
    INSERT INTO dbo.validation_rules (rule_name, target_column, rule_type, description)
    VALUES
        (N'Valid email format', N'email', N'regex', N'Non-null email must match a basic email pattern.'),
        (N'Age range', N'age', N'range', N'Age must be between 0 and 120.'),
        (N'Non-negative spending', N'total_spent', N'minimum', N'Total spending must be zero or greater.'),
        (N'City required', N'city', N'not_blank', N'City must not be null, empty, or whitespace.'),
        (N'Valid registration date', N'registration_date', N'date', N'Date must use YYYY-MM-DD format.');
END;
GO

