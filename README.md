markdown# Algeria Weather Pipeline 🌤️

## Overview
An automated ETL pipeline that fetches real-time weather data 
for major Algerian cities every hour and stores it locally as CSV.

## Motivation
I built this project because weather APIs return deeply nested JSON 
data, which I find interesting to work with. I also chose Algeria 
because it's my country, which makes it easy to verify the data 
accuracy by simply looking outside!

## Tech Stack
- **Python** - Core language
- **Requests** - Fetching data from OpenWeatherMap API
- **Pandas** - Data transformation and processing
- **Apache Airflow** - Pipeline orchestration & scheduling
- **Docker** - Running Airflow locally

## Cities Tracked
Algiers, Oran, Constantine, Annaba, Setif, Batna

## How It Works
Extract → Transform → Load
1. **Extract**: Fetches weather data for each city from OpenWeatherMap API
2. **Transform**: Flattens nested JSON and normalizes data structure
3. **Load**: Appends processed data to a CSV file

## Project Structure
weather_project/
├── dags/
│   └── weather_dag.py
├── src/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── data/
│   └── algeria_weather_report.csv
└── docker-compose.yml
![alt text](image-1.png)
## How to Run
# Install dependencies
uv sync

# Run Airflow
docker compose up -d

Then open: `http://localhost:8081`
