import requests
import os
import time
from dotenv import load_dotenv
import logging

load_dotenv()

logging.basicConfig(filename="weather_algeria.log",
                    level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

api_kay = os.getenv("API_KAY")
ALGERIAN_CITIES = ["Algiers", "Oran", "Constantine", "Annaba", "Setif", "Batna"]

def extract_algeria_weather():
    all_cities_data = [] # 1. إنشاء قائمة لتجميع البيانات
    try:
        for city in ALGERIAN_CITIES:
            url = f"https://api.openweathermap.org/data/2.5/weather?q={city},DZ&appid={api_kay}"
            resepens = requests.get(url)
            resepens.raise_for_status()
            data = resepens.json()
            
            all_cities_data.append(data) # 2. أضف بيانات كل مدينة للقائمة
            
            logging.info(f"✅ تم جلب بيانات: {city}")
            time.sleep(1)
            
        return all_cities_data # 3. أعد القائمة كاملة بدلاً من آخر مدينة فقط
    except Exception as e:
        logging.error(f"حدث خطا {e}")
        return [] # أعد قائمة فارغة في حال الفشل لتجنب كسر المراحل التالية
    

# اليوم عندما تصبح لي قائمة من عدت ولايات او عدت منتجات لا يجب ان ارجعها في شكل متغير بل عليا ان افتح قائمة و اضع كل شيئ فيها []
# هنا اقوم بعمل عدت ولاية لكنني تركت متغير فقط فاصبح يحتفض فقط بي اخر عنصر لذا حولته لهذا الشكل 
