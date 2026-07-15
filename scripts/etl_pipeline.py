import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
import os
from datetime import datetime

# DB Connection
DB_USER = os.getenv('POSTGRES_USER', 'admin')
DB_PASS = os.getenv('POSTGRES_PASSWORD', 'password')
DB_HOST = os.getenv('POSTGRES_HOST', 'localhost')
DB_PORT = os.getenv('POSTGRES_PORT', '5433')
DB_NAME = os.getenv('POSTGRES_DB', 'banking_dw')
DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')

class BankingETL:
    def __init__(self):
        self.engine = create_engine(DATABASE_URI)
        
    def extract(self):
        print("Extracting data...")
        self.df_customers = pd.read_csv(os.path.join(RAW_DIR, 'customers.csv'))
        self.df_accounts = pd.read_csv(os.path.join(RAW_DIR, 'accounts.csv'))
        self.df_transactions = pd.read_csv(os.path.join(RAW_DIR, 'transactions.csv'))
        print(f"Extracted {len(self.df_customers)} customers, {len(self.df_accounts)} accounts, {len(self.df_transactions)} transactions.")

    def validate(self):
        print("Validating data...")
        # Check for essential columns
        assert 'customer_id' in self.df_customers.columns
        assert 'account_id' in self.df_accounts.columns
        assert 'amount' in self.df_transactions.columns
        # Ensure positive amounts
        if (self.df_transactions['amount'] <= 0).any():
            print("Warning: Found transactions with amount <= 0. These will be removed.")
            self.df_transactions = self.df_transactions[self.df_transactions['amount'] > 0]

    def clean(self):
        print("Cleaning data (Missing values & Deduplication)...")
        # Handle missing values
        self.df_customers['occupation'] = self.df_customers['occupation'].fillna('Unknown')
        self.df_customers['city'] = self.df_customers['city'].fillna('Unknown')
        
        # Deduplicate
        initial_len = len(self.df_transactions)
        self.df_transactions.drop_duplicates(subset=['transaction_id'], inplace=True)
        if initial_len != len(self.df_transactions):
            print(f"Removed {initial_len - len(self.df_transactions)} duplicate transactions.")

    def transform(self):
        print("Transforming data...")
        # Dim Date
        self.df_transactions['timestamp'] = pd.to_datetime(self.df_transactions['timestamp'])
        dates = self.df_transactions['timestamp'].dt.date.unique()
        df_date = pd.DataFrame({'full_date': dates})
        df_date['full_date'] = pd.to_datetime(df_date['full_date'])
        df_date['date_id'] = df_date['full_date'].dt.strftime('%Y%m%d').astype(int)
        df_date['year'] = df_date['full_date'].dt.year
        df_date['month'] = df_date['full_date'].dt.month
        df_date['day'] = df_date['full_date'].dt.day
        df_date['quarter'] = df_date['full_date'].dt.quarter
        df_date['day_of_week'] = df_date['full_date'].dt.dayofweek
        df_date['is_weekend'] = df_date['day_of_week'].isin([5, 6])
        self.dim_date = df_date
        
        # Dim Location
        cities = self.df_customers['city'].unique()
        self.dim_location = pd.DataFrame({'city': cities})
        self.dim_location['location_id'] = range(1, len(self.dim_location) + 1)
        
        # Enrich Transactions with date_id and location_id and customer_id
        self.df_transactions['date_id'] = self.df_transactions['timestamp'].dt.strftime('%Y%m%d').astype(int)
        
        # Merge to get customer_id into transactions
        tx_acc = self.df_transactions.merge(self.df_accounts[['account_id', 'customer_id']], on='account_id', how='left')
        tx_acc_cust = tx_acc.merge(self.df_customers[['customer_id', 'city']], on='customer_id', how='left')
        tx_final = tx_acc_cust.merge(self.dim_location, on='city', how='left')
        
        self.fact_transactions = tx_final[['transaction_id', 'account_id', 'customer_id', 'date_id', 'location_id', 'transaction_type', 'merchant_category', 'amount', 'timestamp']]

    def load(self):
        print("Loading data into warehouse...")
        # Note: Using method='multi' and chunksize can still be slow for 1M records in pandas.
        # In a real production scenario, we'd use COPY command from psycopg2 for bulk inserts.
        # For demonstration, we'll stick to to_sql but use a reasonable chunksize.
        
        with self.engine.begin() as conn:
            print("Truncating existing tables to prevent duplicate keys...")
            conn.execute(text("TRUNCATE TABLE warehouse.fact_transactions CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_date CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_location CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_customers CASCADE;"))
            conn.execute(text("TRUNCATE TABLE warehouse.dim_accounts CASCADE;"))
            
            print("Loading dim_date...")
            self.dim_date.to_sql('dim_date', conn, schema='warehouse', if_exists='append', index=False)
            print("Loading dim_location...")
            self.dim_location.to_sql('dim_location', conn, schema='warehouse', if_exists='append', index=False)
            print("Loading dim_customers...")
            self.df_customers.to_sql('dim_customers', conn, schema='warehouse', if_exists='append', index=False)
            print("Loading dim_accounts...")
            self.df_accounts.to_sql('dim_accounts', conn, schema='warehouse', if_exists='append', index=False)
            print("Loading fact_transactions (this might take a few minutes)...")
            self.fact_transactions.to_sql('fact_transactions', conn, schema='warehouse', if_exists='append', index=False, chunksize=10000)
        print("Load complete.")

    def run_pipeline(self):
        self.extract()
        self.validate()
        self.clean()
        self.transform()
        self.load()
        print("ETL Pipeline Finished Successfully.")

if __name__ == "__main__":
    etl = BankingETL()
    etl.run_pipeline()
