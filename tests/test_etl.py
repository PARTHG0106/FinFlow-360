import pytest
import pandas as pd
import numpy as np

def test_data_validation():
    # Simulate extraction
    data = {
        'customer_id': ['1', '2'],
        'account_id': ['a1', 'a2'],
        'amount': [100.0, -50.0]
    }
    df = pd.DataFrame(data)
    
    # Simulate validation
    assert 'customer_id' in df.columns
    assert 'amount' in df.columns
    
    df_valid = df[df['amount'] > 0]
    
    assert len(df_valid) == 1
    assert df_valid.iloc[0]['amount'] == 100.0

def test_data_cleaning():
    data = {
        'customer_id': ['1', '2'],
        'occupation': ['Engineer', np.nan],
        'city': [np.nan, 'New York']
    }
    df = pd.DataFrame(data)
    
    # Clean
    df['occupation'] = df['occupation'].fillna('Unknown')
    df['city'] = df['city'].fillna('Unknown')
    
    assert df.iloc[1]['occupation'] == 'Unknown'
    assert df.iloc[0]['city'] == 'Unknown'

def test_dim_date_generation():
    df = pd.DataFrame({'timestamp': ['2023-01-01T12:00:00', '2023-01-02T15:30:00']})
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    dates = df['timestamp'].dt.date.unique()
    df_date = pd.DataFrame({'full_date': dates})
    df_date['full_date'] = pd.to_datetime(df_date['full_date'])
    df_date['date_id'] = df_date['full_date'].dt.strftime('%Y%m%d').astype(int)
    
    assert len(df_date) == 2
    assert df_date.iloc[0]['date_id'] == 20230101
