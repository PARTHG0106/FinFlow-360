-- Create Schema
CREATE SCHEMA IF NOT EXISTS warehouse;

-- Dimension: Date
CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_id INT PRIMARY KEY,
    full_date DATE NOT NULL,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL,
    quarter INT NOT NULL,
    day_of_week INT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

-- Dimension: Location
CREATE TABLE IF NOT EXISTS warehouse.dim_location (
    location_id SERIAL PRIMARY KEY,
    city VARCHAR(100) UNIQUE NOT NULL
);

-- Dimension: Customers
CREATE TABLE IF NOT EXISTS warehouse.dim_customers (
    customer_key SERIAL PRIMARY KEY, -- Surrogate key
    customer_id VARCHAR(50) UNIQUE NOT NULL, -- Natural key
    name VARCHAR(100) NOT NULL,
    age INT,
    city VARCHAR(100),
    occupation VARCHAR(100),
    annual_income NUMERIC(15, 2),
    credit_score INT,
    join_date DATE
);

-- Dimension: Accounts
CREATE TABLE IF NOT EXISTS warehouse.dim_accounts (
    account_key SERIAL PRIMARY KEY, -- Surrogate key
    account_id VARCHAR(50) UNIQUE NOT NULL, -- Natural key
    customer_id VARCHAR(50) NOT NULL,
    account_type VARCHAR(50),
    balance NUMERIC(15, 2),
    created_at TIMESTAMP
);

-- Fact: Transactions
CREATE TABLE IF NOT EXISTS warehouse.fact_transactions (
    transaction_key SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50) UNIQUE NOT NULL,
    account_id VARCHAR(50) NOT NULL,
    customer_id VARCHAR(50) NOT NULL, -- Denormalized for faster analytics
    date_id INT NOT NULL,
    location_id INT NOT NULL,
    transaction_type VARCHAR(20) NOT NULL,
    merchant_category VARCHAR(50),
    amount NUMERIC(15, 2) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    CONSTRAINT fk_date FOREIGN KEY (date_id) REFERENCES warehouse.dim_date(date_id),
    CONSTRAINT fk_location FOREIGN KEY (location_id) REFERENCES warehouse.dim_location(location_id),
    CONSTRAINT fk_customer FOREIGN KEY (customer_id) REFERENCES warehouse.dim_customers(customer_id),
    CONSTRAINT fk_account FOREIGN KEY (account_id) REFERENCES warehouse.dim_accounts(account_id)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_fact_date ON warehouse.fact_transactions(date_id);
CREATE INDEX IF NOT EXISTS idx_fact_customer ON warehouse.fact_transactions(customer_id);
CREATE INDEX IF NOT EXISTS idx_fact_account ON warehouse.fact_transactions(account_id);
CREATE INDEX IF NOT EXISTS idx_fact_merchant ON warehouse.fact_transactions(merchant_category);
