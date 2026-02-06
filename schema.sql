CREATE DATABASE fraud_detection;
CREATE TABLE transactions (
    transaction_id BIGINT PRIMARY KEY,
    user_id BIGINT,
    timestamp TIMESTAMP,
    amount FLOAT,
    address VARCHAR(255),
    country VARCHAR(100),
    is_fraud BOOLEAN
);
