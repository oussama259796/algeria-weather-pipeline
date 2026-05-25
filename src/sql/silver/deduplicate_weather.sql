WITH flattened_weather AS(
    SELECT
    data_content ->> 'name' AS city,
    data_content -> 'sys' ->> 'country' AS country,
    ((data_content -> 'main' ->> 'temp'):: DECIMAL - 273.15):: DECIMAL(5, 2) AS temperature ,
    ((data_content -> 'main' ->> 'temp_min'):: DECIMAL - 273.15):: DECIMAL(5, 2) AS temp_min,
    ((data_content -> 'main' ->> 'temp_max'):: DECIMAL - 273.15):: DECIMAL(5, 2) AS temp_max,
    (data_content -> 'main' ->> 'humidity'):: INT AS humidity,
    (data_content -> 'wind' ->> 'speed'):: DECIMAL wind_Speed,
    data_content -> 'weather' -> 0 ->> 'description' AS condition,
    extracted_at
    FROM
    bronze.raw_weather
),
deduplicated_data AS(
    SELECT * ,
        ROW_NUMBER() OVER(PARTITION BY city ORDER BY extracted_at DESC) AS rn
        FROM
        flattened_weather
)

INSERT INTO silver.cleaned_weather(
    city,
    country,
    temperature,
    temp_min,
    temp_max,
    humidity,
    wind_Speed,
    condition,
    extracted_at
)

SELECT 
    city,
    country,
    temperature,
    temp_min,
    temp_max,
    humidity,
    wind_Speed,
    condition,
    extracted_at
FROM deduplicated_data
WHERE rn = 1
ON CONFLICT (city) 
DO UPDATE SET 
    temperature = EXCLUDED.temperature,
    temp_min = EXCLUDED.temp_min,
    temp_max = EXCLUDED.temp_max,
    humidity = EXCLUDED.humidity, 
    wind_speed = EXCLUDED.wind_speed,
    condition = EXCLUDED.condition,
    extracted_at = EXCLUDED.extracted_at;