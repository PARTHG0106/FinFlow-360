# Architecture Diagram

```mermaid
graph TD
    A[Faker / Python] -->|Generates| B(Raw CSV Data)
    B -->|Ingested by| C(Airflow DAG)
    C -->|Extract & Validate| D(Pandas DataFrames)
    D -->|Clean & Deduplicate| E(Processed Data)
    E -->|Transform| F(Star Schema Layout)
    F -->|Load via SQLAlchemy| G[(PostgreSQL Warehouse)]
    G -->|Analytics Engine| H(SQL Queries / Dashboards)
    
    subgraph "Docker Container"
    G
    end
    
    subgraph "Airflow Environment"
    C
    D
    E
    F
    end
```
