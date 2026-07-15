# Banking Customer Analytics Data Platform

A complete, production-grade end-to-end Data Engineering project simulating a modern banking data platform.

## Architecture

This project leverages Python, Pandas, PostgreSQL, and Apache Airflow within a Dockerized environment to extract, validate, clean, transform, and load over 1 million synthetic banking transactions into a Star Schema data warehouse.

## Features

- **Synthetic Data Generation**: Generates 100,000+ customers and 1,000,000+ transactions using Python `Faker`.
- **ETL/ELT Pipeline**: Modular data processing pipeline handling validation, deduplication, and transformation.
- **Data Warehousing**: PostgreSQL implemented with a Star Schema (1 Fact, 4 Dimensions) optimized for read-heavy OLAP queries.
- **Airflow Orchestration**: Directed Acyclic Graph (DAG) for daily scheduled pipeline execution, including error handling.
- **Analytics**: Pre-written SQL scripts for business intelligence, risk analytics, and customer segmentation.
- **Containerization**: Easily deployable using Docker Compose.

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repo-url>
   cd banking-data-platform
   ```

2. **Create a virtual environment and install dependencies**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Start the Database**:
   ```bash
   docker-compose up -d
   ```
   *This starts the PostgreSQL database and automatically executes `warehouse/setup.sql` to build the schemas.*

4. **Generate the Dataset**:
   ```bash
   python scripts/generate_data.py
   ```
   *This will output CSVs into the `data/raw/` directory. Note: Generating 1.1M records might take a few minutes.*

5. **Run the ETL Pipeline manually**:
   ```bash
   python scripts/etl_pipeline.py
   ```
   *Or you can trigger the Airflow DAG if you deploy Airflow locally using standard configurations.*

6. **Run Analytics Tests**:
   ```bash
   pytest tests/
   ```

## Repository Structure

See the `docs/` folder for Architecture Diagrams, Data Flow Diagrams, and ER Diagrams.
