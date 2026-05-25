# ملاحظة: هذا الملف للمرجعية فقط
# الـ transformation انتقلت إلى sql/

import json
import pandas as pd
import logging


logger = logging.getLogger(__name__)

def transform_weather_data(raw_data):
    try:    
        if isinstance(raw_data , str):
            data = json.loads(raw_data)
        else:
            data = raw_data
            logging.error("Data type failure")
            return pd.DataFrame()
        
        processed_data = []
        
        # التعامل مع البيانات سواء كانت قائمة مدن أو مدينة واحدة
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            items = data.get("data", [])
        else:
            logger.error("Unsupported data type, unable to process")
            return pd.DataFrame()
        
        
        for city_data in items:
            # التأكد أن city_data هو قاموس فعلاً
            if not isinstance(city_data, dict):
                continue    

                
            record = {
                "City": city_data.get("name"),
                "Country": city_data.get("sys", {}).get("country"),
                "Temperature (C)": round(city_data.get("main", {}).get("temp", 273.15) - 273.15, 2),
                "Humidity (%)": city_data.get("main", {}).get("humidity"),
                "Wind Speed (m/s)": city_data.get("wind", {}).get("speed"),
                "Condition": city_data.get("weather", [{}])[0].get("description"),
                "Timestamp": pd.to_datetime(city_data.get("dt"), unit='s') if city_data.get("dt") else None
            }
            processed_data.append(record)
        logging.info(f"Transformed {len(processed_data)} city successfully.")
        df =  pd.DataFrame(processed_data)
        return df
    except Exception as e:
        logging.exception(f"Transform failed due to: {e}")
        return pd.DataFrame()