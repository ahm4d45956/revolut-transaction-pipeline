from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import psycopg2

DB_CONFIG = {
    "dbname": "transaction_pipeline",
    "user": "postgres",
    "password": "Spiderman45956",
    "host": "localhost",
    "port": 5432,
}

VIEWS = [
    "daily_transaction_metrics",
    "currency_transaction_metrics",
    "user_transaction_metrics",
    "user_transaction_features",
]


def refresh_views():
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    for view in VIEWS:
        cursor.execute(f"REFRESH MATERIALIZED VIEW {view};")

    conn.commit()
    cursor.close()
    conn.close()


default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "start_date": datetime(2026, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="refresh_analytics_pipeline",
    default_args=default_args,
    description="Refresh analytics materialized views",
    schedule_interval="@hourly",
    catchup=False,
) as dag:

    refresh_task = PythonOperator(
        task_id="refresh_materialized_views",
        python_callable=refresh_views,
    )

    refresh_task
