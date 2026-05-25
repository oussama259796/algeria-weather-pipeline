CREATE SCHEMA IF NOT EXISTS silver;

CREATE TABLE IF NOT EXISTS silver.cleaned_weather(
    city VARCHAR (50) UNIQUE,
    Country VARCHAR(50),
    Temperature DECIMAL(5, 2),
    temp_min DECIMAL(5, 2),
    temp_max DECIMAL(5,2),
    Humidity INT,
    Wind_Speed DECIMAL (5, 2),
    Condition VARCHAR (50),
    extracted_at TIMESTAMP,
    PRIMARY KEY (city, extracted_at)
)