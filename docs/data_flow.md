# Data Flow Diagram

```mermaid
sequenceDiagram
    participant S as Source (generate_data.py)
    participant Raw as Raw Data Directory
    participant ETL as ETL Pipeline (Airflow)
    participant Processed as Staging Directory
    participant DB as PostgreSQL (Data Warehouse)
    participant A as Analytics Layer

    S->>Raw: Write customers, accounts, transactions CSVs
    ETL->>Raw: Read Raw Data
    ETL->>ETL: Validate Schema & Quality
    ETL->>Processed: Save Validated Data
    ETL->>Processed: Clean & Deduplicate Data
    ETL->>ETL: Generate Dimension & Fact Tables
    ETL->>Processed: Save Transformed Data
    ETL->>DB: Bulk Insert via SQLAlchemy (to_sql)
    A->>DB: Run Analytical Queries (Aggregation, Filtering)
```
