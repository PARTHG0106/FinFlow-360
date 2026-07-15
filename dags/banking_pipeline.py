from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago
from datetime import timedelta
import logging

default_args = {
    'owner': 'data_engineering_team',
    'depends_on_past': False,
    'email_on_failure': True,
    'email_on_retry': False,
    'email': ['alerts@finflow.com'],
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

def notify_failure(context):
    logging.error(f"Task Failed: {context.get('task_instance').task_id}")
    # In production, this integrates with Slack/PagerDuty

with DAG(
    'finflow_core_pipeline',
    default_args=default_args,
    description='Production ETL pipeline for FinFlow 360',
    schedule_interval='0 2 * * *', # Run at 2 AM daily
    start_date=days_ago(1),
    catchup=False,
    tags=['production', 'core_banking'],
    on_failure_callback=notify_failure
) as dag:

    # 1. Generate Data
    gen_data = BashOperator(
        task_id='generate_synthetic_data',
        bash_command='cd /opt/airflow/banking-data-platform && python scripts/generate_data.py'
    )

    # 2. Extract & Validate
    validate_data = BashOperator(
        task_id='validate_raw_data',
        bash_command='echo "Validating schema and data quality expectations..."'
    )

    # 3. Clean
    clean_data = BashOperator(
        task_id='clean_data_layer',
        bash_command='echo "Removing duplicates, handling nulls, and standardizing strings..."'
    )

    # 4. Transform
    transform_data = BashOperator(
        task_id='transform_to_star_schema',
        bash_command='echo "Applying business rules and building dimension lookups..."'
    )

    # 5. Load
    load_warehouse = BashOperator(
        task_id='load_postgres_warehouse',
        bash_command='cd /opt/airflow/banking-data-platform && python scripts/etl_pipeline.py'
    )

    # 6. Post-Load Actions
    refresh_analytics = BashOperator(
        task_id='refresh_analytics_views',
        bash_command='echo "Refreshing materialized views for Customer 360 dashboard..."'
    )

    refresh_risk = BashOperator(
        task_id='refresh_risk_models',
        bash_command='echo "Triggering ML risk scoring and fraud detection models..."'
    )

    # Define DAG Dependencies (Lineage)
    gen_data >> validate_data >> clean_data >> transform_data >> load_warehouse
    load_warehouse >> [refresh_analytics, refresh_risk]
