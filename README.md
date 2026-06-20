# -Scheduled-ETL-Pipeline-with-Apache-Airflow-for-E-commerce-Order-Processing

# E-commerce ETL Pipeline with Apache Airflow

## Overview
This project builds a scheduled ETL pipeline using Apache Airflow to process e-commerce order data, validate it, quarantine invalid records, and load clean data into a MySQL warehouse.

## Project Structure
- `dags/` Airflow DAG definition
- `etl_scripts/` ETL, validation, and transformation logic
- `data/raw_orders/` Input files
- `sql/` Database schema initialization
- `tests/` Unit tests
- `docker-compose.yml` Multi-container orchestration

## Tech Stack
- Apache Airflow
- MySQL 8
- Pandas
- Docker Compose
- Pytest

## Setup

### 1. Copy env file
```powershell
Copy-Item .env.example .env
```

### 2. Generate raw data
```powershell
python etl_scripts/data_generator.py
```

### 3. Start containers
```powershell
docker-compose up -d --build
```

### 4. Access Airflow
- URL: [http://localhost:8080](http://localhost:8080)
- Username: `admin`
- Password: `admin`

## DAG
DAG ID: `ecommerce_etl`

Tasks:
1. `ingest_raw_data`
2. `transform_and_validate_data`
3. `load_fact_data_incrementally`

Schedule: Daily

## Quarantine Strategy
Invalid records are not allowed to fail the whole pipeline. Instead:
- They are written to `error_records`
- The full failing record is preserved in `source_data`
- The validation reason is stored in `error_message`

This pattern protects production reliability and supports reprocessing later.

## Testing
Run tests inside the ETL container:
```powershell
docker-compose exec airflow-webserver pytest tests/
```

## Stop services
```powershell
docker-compose down
```