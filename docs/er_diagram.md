# Entity Relationship Diagram (Star Schema)

```mermaid
erDiagram
    fact_transactions {
        int transaction_key PK
        string transaction_id UK
        string account_id FK
        string customer_id FK
        int date_id FK
        int location_id FK
        string transaction_type
        string merchant_category
        float amount
        datetime timestamp
    }
    
    dim_customers {
        int customer_key PK
        string customer_id UK
        string name
        int age
        string city
        string occupation
        float annual_income
        int credit_score
        date join_date
    }
    
    dim_accounts {
        int account_key PK
        string account_id UK
        string customer_id
        string account_type
        float balance
        datetime created_at
    }
    
    dim_date {
        int date_id PK
        date full_date
        int year
        int month
        int day
        int quarter
        int day_of_week
        boolean is_weekend
    }
    
    dim_location {
        int location_id PK
        string city UK
    }

    fact_transactions }|--|| dim_customers : "makes"
    fact_transactions }|--|| dim_accounts : "belongs to"
    fact_transactions }|--|| dim_date : "occurs on"
    fact_transactions }|--|| dim_location : "happens at"
```
