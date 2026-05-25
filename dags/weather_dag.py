from pendulum import datetime
from airflow.sdk import dag, task
from src.scripts.ingest import ingest
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator


@dag(
    dag_id="weather-dag",
    start_date=datetime(2026, 5, 1),
    schedule= "@hourly",
    catchup =False,
    template_searchpath="/opt/airflow/src/sql",
    tags = ["engineering", "weather"],
    default_args={
        "retries": 3
    }
)

def weather_pipeline():

    @task
    def extract_task():
        ingest()
    
    run_silver = SQLExecuteQueryOperator(
        task_id="run_silver_sql",
        conn_id= "weather_postgres",
        sql="silver/deduplicate_weather.sql"

    )
    extract_task() >> run_silver

  
pipeline = weather_pipeline()
