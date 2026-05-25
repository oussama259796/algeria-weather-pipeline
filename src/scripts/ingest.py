import requests
import os
import time
import logging
import json
from dotenv import load_dotenv
import psycopg
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry 

load_dotenv()


logger = logging.getLogger(__name__)

api_kay = os.getenv("API_KAY")
url = os.getenv("API_URL")


ALGERIAN_CITIES = [
    "Adrar", "Chlef", "Laghouat", "Oum El Bouaghi", "Batna", "Bejaia", "Biskra", "Bechar", 
    "Blida", "Bouira", "Tamanrasset", "Tebessa", "Tlemcen", "Tiaret", "Tizi Ouzou", "Algiers", 
    "Djelfa", "Jijel", "Setif", "Saida", "Skikda", "Sidi Bel Abbes", "Annaba", "Guelma", 
    "Constantine", "Medea", "Mostaganem", "M'Sila", "Mascara", "Ouargla", "Oran", "El Bayadh", 
    "Illizi", "Bordj Bou Arreridj", "Boumerdes", "El Tarf", "Tindouf", "Tissemsilt", "El Oued", 
    "Khenchela", "Souk Ahras", "Tipaza", "Mila", "Ain Defla", "Naama", "Ain Temouchent", 
    "Ghardaia", "Relizane"
]
MAX_TIMEOUT_RETRIES = 3
DB_CONN_STRING = os.getenv("DATABASE_URL")
def extract_algeria_weather():

    retry_strategy = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    with requests.Session()as session:
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        for city in ALGERIAN_CITIES:
            timeout_retries=0

            while timeout_retries < MAX_TIMEOUT_RETRIES:
                try:
                    
                    start_time = time.time()

                    params = {
                        "q":city,
                        "appid": api_kay
                    }

                    response = session.get(url, params=params, timeout=(3,10))
                    duration = round(time.time() - start_time, 2)

                    response.raise_for_status()
                    data = response.json()
                    logger.info(f"City: {city} | time: {duration}s")

                    timeout_retries = 0

                    yield{
                        "city" : city,
                        "data" : data
                    }

                    time.sleep(1)
                    break
                except requests.Timeout as e:
                    timeout_retries += 1
                    if timeout_retries >= MAX_TIMEOUT_RETRIES :
                        logger.error(f"Timeout exceeded the maximum number of attempts on city {city}. Extraction stopped.")
                        return
                    logger.warning(f"Timeout on page {city}. Attempt {timeout_retries}/{MAX_TIMEOUT_RETRIES}...")
                    time.sleep(3)

                except requests.HTTPError as e :
                    logger.error(f"HTTP categorical error on page {city}: {e}")
                    raise

                except requests.RequestException as e:
                    logger.error(f"Request error on page {city}: {e}")
                    raise

                except Exception as e:
                    logger.error(f"Error during extraction: {e}")
                    raise
            
def load_to_bronze(raw_data):
    insert_query = """
        INSERT INTO bronze.raw_weather(data_content)
        VALUES (%s);
        """
    try:
        with psycopg.connect(DB_CONN_STRING) as conn:
            with conn.cursor()as cur:

                cur.execute(insert_query,(json.dumps(raw_data),))

            conn.commit()
            logger.info(f"Successfully ingested snapshot into Bronze Layer.")

    except Exception as e:
        logging.error(f"Critical Error Pipeline broken: {e}")


def ingest():
    for batch in extract_algeria_weather():
        load_to_bronze(batch["data"])


        
if __name__ == "__main__":
    logger.info("Pipeline Starting Extraction and Loading process...")
    ingest()
    logger.info("Pipeline All batches processed successfully.")