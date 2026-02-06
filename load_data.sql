USE fraud_detection;
GO

BULK INSERT transactions
FROM 'C:\Fraud_data.csv'
WITH (
    FIRSTROW = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR = '\n',
    TABLOCK
);
GO
