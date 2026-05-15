from pendulum import datetime
from airflow.sdk import dag, task
from src.extract import extract_algeria_weather
from src.transform import transform_weather_data
from src.load import load_to_csv


@dag(
    dag_id="weather-dag",
    start_date=datetime(2026, 5, 1),
    schedule= "@hourly",
    catchup =False,
    tags = ["engineering", "weather"],
    default_args={
        "retries": 3
    }
)

def weather_pipeline():

    @task
    def extract_task():
        return extract_algeria_weather()
    
    @task
    def transform_task(raw_data):
        return transform_weather_data(raw_data)
    
    @task
    def load_task(df):
        return load_to_csv(df)
    

    raw_data = extract_task()
    df = transform_task(raw_data)
    load_task(df)

pipeline = weather_pipeline()
