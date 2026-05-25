import logging
import subprocess
from src.scripts.ingest import ingest
from src.utils.logger import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

def run_sql(sql_file: str):
    command = [
        "docker", "exec", "-i",
        "weatherproject-postgres-1",
        "psql", "-U", "oussama", "-d", "weather_db",
        "--set=ON_ERROR_STOP=1"
    ]
    try:
        with open(sql_file, "r", encoding="utf-8") as f:
            # check=True تجعل السكريبت يرمي Exception إذا فشل كود الـ SQL داخل الحاوية
            subprocess.run(command, stdin=f, check=True)
        logger.info(f"Successfully executed SQL script: {sql_file}")
    except subprocess.CalledProcessError as e:
        logger.error(f"💥 Failed to execute SQL script {sql_file}. Error: {e}")
        raise e

def main():
    logger.info("🚀 Starting End-to-End Weather ELT Pipeline...")
    
    # 1. Extract + Load (Python Ingestion to Bronze)
    logger.info("Step 1: Ingesting raw data from API to Bronze layer...")
    ingest()
        
    # 2. Transform in SQL (ELT Pushdown)
    # 🛠️ التعديل الجوهري: التنظيف أولاً ثم حذف التكرار
    logger.info("Step 2: Processing data layout (Bronze -> Silver)...")
    run_sql("src/sql/silver/create_clean_weather.sql")
    
    logger.info("Step 3: Removing duplicate records from Silver layer...")
    run_sql("src/sql/silver/deduplicate_weather.sql")
    
    logger.info("🎉 Pipeline execution finished successfully.")

if __name__ == "__main__":
    main()