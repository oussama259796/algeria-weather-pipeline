import pandas as pd
import os
import logging

logger = logging.getLogger("airflow.task")


def load_to_csv(df):

    file_path = "/opt/airflow/data/algeria_weather_report.csv"

    try:

        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        df.to_csv(
            file_path,
            mode="a",
            index=False,
            header=not os.path.exists(file_path),
            encoding='utf-8'
        )

        logger.info(
            f"CSV load success: {len(df)} rows appended"
        )

    except Exception as e:

        logger.error(f"CSV load failed: {str(e)}")

        raise