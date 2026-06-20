from datetime import timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.dates import days_ago

from etl_scripts.pipeline_tasks import (
    ingest_raw_data,
    transform_and_validate_data,
    load_fact_data_incrementally,
)

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 3,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="ecommerce_etl",
    default_args=default_args,
    description="Scheduled ETL pipeline for e-commerce orders",
    start_date=days_ago(1),
    schedule_interval="@daily",
    catchup=False,
    tags=["etl", "ecommerce", "mysql"],
) as dag:

    ingest_task = PythonOperator(
        task_id="ingest_raw_data",
        python_callable=ingest_raw_data,
    )

    transform_task = PythonOperator(
        task_id="transform_and_validate_data",
        python_callable=transform_and_validate_data,
    )

    load_task = PythonOperator(
        task_id="load_fact_data_incrementally",
        python_callable=load_fact_data_incrementally,
    )

    ingest_task >> transform_task >> load_task
