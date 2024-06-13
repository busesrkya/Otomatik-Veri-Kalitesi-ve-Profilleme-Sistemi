USE master;
GO

IF DB_ID(N'DataQualityDB') IS NULL
BEGIN
    CREATE DATABASE DataQualityDB;
    PRINT 'DataQualityDB created.';
END
ELSE
    PRINT 'DataQualityDB already exists.';
GO

