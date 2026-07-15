import pandas as pd
import numpy as np
from faker import Faker
import random
import os
import uuid
from datetime import datetime

# Initialize Faker with Indian locale (Phase 7)
fake = Faker('en_IN')
Faker.seed(42)
np.random.seed(42)
random.seed(42)

# Configuration
NUM_CUSTOMERS = 100_000
NUM_TRANSACTIONS = 1_000_000
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')

def generate_customers(num_records):
    customers = []
    occupations = ['Software Engineer', 'Data Scientist', 'Product Manager', 'Chartered Accountant', 'Doctor', 'Business Analyst', 'Teacher', 'Banker', 'Consultant']
    cities = ['Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Pune', 'Chennai', 'Kolkata', 'Ahmedabad']
    
    for _ in range(num_records):
        customers.append({
            'customer_id': str(uuid.uuid4()),
            'name': fake.name(),
            'age': random.randint(21, 75),
            'city': random.choice(cities),
            'occupation': random.choice(occupations),
            'annual_income': round(random.uniform(500000, 5000000), 2), # 5L to 50L INR
            'credit_score': random.randint(500, 900),
            'join_date': fake.date_between(start_date='-5y', end_date='today').isoformat()
        })
    return pd.DataFrame(customers)

def generate_accounts(customer_ids):
    accounts = []
    account_types = ['Savings', 'Current', 'Salary', 'Credit Card', 'Fixed Deposit']
    
    for cust_id in customer_ids:
        num_accounts_for_cust = random.randint(1, 3)
        for _ in range(num_accounts_for_cust):
            accounts.append({
                'account_id': str(uuid.uuid4()),
                'customer_id': cust_id,
                'account_type': random.choice(account_types),
                'balance': round(random.uniform(10000, 5000000), 2),
                'created_at': fake.date_time_between(start_date='-5y', end_date='now').isoformat()
            })
    return pd.DataFrame(accounts)

def generate_transactions(account_ids, num_records):
    transactions = []
    transaction_types = ['Credit', 'Debit']
    merchants = ['Amazon India', 'Flipkart', 'Swiggy', 'Zomato', 'BigBasket', 'Reliance Digital', 'DMart', 'Myntra', 'Paytm', 'LIC', 'SBI Mutual Fund', 'BESCOM', 'Salary Credit']
    
    for _ in range(num_records):
        merchant = random.choice(merchants)
        ttype = 'Credit' if merchant == 'Salary Credit' else random.choice(transaction_types)
        amount = round(random.uniform(100, 150000), 2) if merchant != 'Salary Credit' else round(random.uniform(40000, 300000), 2)
        
        transactions.append({
            'transaction_id': str(uuid.uuid4()),
            'account_id': random.choice(account_ids),
            'transaction_type': ttype,
            'merchant_category': merchant,
            'amount': amount,
            'timestamp': fake.date_time_between(start_date='-1y', end_date='now').isoformat()
        })
    return pd.DataFrame(transactions)

def main():
    print("Starting Indian Banking Data Generation...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print(f"Generating {NUM_CUSTOMERS} customers...")
    df_customers = generate_customers(NUM_CUSTOMERS)
    df_customers.to_csv(os.path.join(OUTPUT_DIR, 'customers.csv'), index=False)
    
    print("Generating accounts...")
    df_accounts = generate_accounts(df_customers['customer_id'].tolist())
    df_accounts.to_csv(os.path.join(OUTPUT_DIR, 'accounts.csv'), index=False)
    
    print(f"Generating {NUM_TRANSACTIONS} transactions...")
    df_transactions = generate_transactions(df_accounts['account_id'].tolist(), NUM_TRANSACTIONS)
    df_transactions.to_csv(os.path.join(OUTPUT_DIR, 'transactions.csv'), index=False)
    
    print("Data generation complete.")

if __name__ == "__main__":
    main()
