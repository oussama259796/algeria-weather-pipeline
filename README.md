# 🌤️ Algeria Weather ELT Pipeline

> A production-style **ELT pipeline** that ingests real-time weather data for major Algerian cities every hour — storing raw payloads in PostgreSQL and transforming them using SQL.

---

## Pipeline Overview

![DAG Graph](dag_graph.png)

```
Extract → Load Raw (Bronze) → Transform with SQL (Silver)
```

| Layer | Storage | Description |
|-------|---------|-------------|
| 🟤 Bronze | PostgreSQL JSONB | Raw API snapshots, no schema enforced |
| ⚪ Silver | PostgreSQL Table | Cleaned, flattened, deduplicated records |

---

## Why ELT over ETL?

This project started as an ETL pipeline — transform in Python, load to CSV.

The problem: data could be lost mid-transformation before anything was persisted.

After switching to ELT:

- ✅ Raw data is **secured in Bronze first** — always recoverable
- ✅ Transformations run **inside PostgreSQL using SQL** — no memory pressure
- ✅ Full **idempotency** — replay any transformation without re-extracting
- ✅ Clean **separation of concerns** between ingestion and business logic

---

## Tech Stack

| Tool | Role |
|------|------|
| Python 3.14 | Extraction engine |
| Requests + HTTPAdapter | Resilient API calls with retry strategy |
| psycopg3 | PostgreSQL async driver |
| PostgreSQL 16 | Raw storage + SQL transformation layer |
| Apache Airflow 3 | Orchestration and hourly scheduling |
| SQLExecuteQueryOperator | Executing SQL files directly from Airflow |
| Docker | Local Airflow + PostgreSQL environment |

---

## Resilient Extraction

The extractor is built to never crash silently:

```python
Retry(
    total=5,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    respect_retry_after_header=True
)
```

- Handles **429 rate limiting** with `Retry-After` header
- Per-city **timeout retry loop** — one city failing won't stop the rest
- Full exception hierarchy: `Timeout` → `HTTPError` → `RequestException`

---

## SQL Transformation (Silver Layer)

Deduplication using Window Functions:

```sql
ROW_NUMBER() OVER(PARTITION BY city ORDER BY extracted_at DESC) AS rn
```

Only the latest snapshot per city is promoted to Silver — ensuring clean, non-redundant data.

---

## Wilayas Tracked

All 48 Algerian wilayas:

`Adrar` · `Chlef` · `Laghouat` · `Oum El Bouaghi` · `Batna` · `Bejaia` · `Biskra` · `Bechar` · `Blida` · `Bouira` · `Tamanrasset` · `Tebessa` · `Tlemcen` · `Tiaret` · `Tizi Ouzou` · `Algiers` · `Djelfa` · `Jijel` · `Setif` · `Saida` · `Skikda` · `Sidi Bel Abbes` · `Annaba` · `Guelma` · `Constantine` · `Medea` · `Mostaganem` · `M'Sila` · `Mascara` · `Ouargla` · `Oran` · `El Bayadh` · `Illizi` · `Bordj Bou Arreridj` · `Boumerdes` · `El Tarf` · `Tindouf` · `Tissemsilt` · `El Oued` · `Khenchela` · `Souk Ahras` · `Tipaza` · `Mila` · `Ain Defla` · `Naama` · `Ain Temouchent` · `Ghardaia` · `Relizane`gi

---

## Project Structure

```
weather_pipeline/
├── dags/
│   ├── weather_dag.py
├── src/
│   ├── scripts/
│   │   └── ingest.py
│   └── utils/
│       └── logger.py
│   └── sql/
│       └── silver/
│           ├── create_clean_weather.sql
│           └── deduplicate_weather.sql
             bronze/
│           ├── create_bronze_table.sql
├── docker-compose.yml
└── .env.example
```

---

## How to Run

```bash
git clone https://github.com/oussama259796/algeria-weather-pipeline.git
cd algeria-weather-pipeline

cp .env.example .env
# Fill in your API key and DB credentials

docker compose up -d
uv sync
```

Open `http://localhost:8080` → trigger `weather-dag`

---

## Environment Variables

```env
API_KEY=your_openweathermap_key
API_URL=https://api.openweathermap.org/data/2.5/weather
DATABASE_URL=postgresql://user:password@localhost:5432/weather_db
FERNET_KEY=your_fernet_key
```