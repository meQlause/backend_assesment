# Backend Assessment Project

This project consists of a mock server (Flask) and a pipeline service (FastAPI) orchestrated using Docker Compose.

## How to Run

1. Build and start all services in detached mode:
   docker-compose up -d

## How to Test

### 1. Test Mock Server (Flask)

Verify that the mock server is running and serving data.

- **Browser/Generic**: [http://localhost:5000/api/customers?page=1&limit=5](http://localhost:5000/api/customers?page=1&limit=5)
- **PowerShell**: `Invoke-RestMethod -Uri "http://localhost:5000/api/customers?page=1&limit=5"`
- **cURL**: `curl -G "http://localhost:5000/api/customers" --data-urlencode "page=1" --data-urlencode "limit=5"`

### 2. Trigger Data Ingestion

Fetch data from the mock server and store it into PostgreSQL.

- **PowerShell**: `Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/ingest"`
- **cURL**: `curl -X POST http://localhost:8000/api/ingest`

### 3. Query PostgreSQL Data (FastAPI)

Verify that the data has been ingested into the database.

- **Browser/Generic**: [http://localhost:8000/api/customers?page=1&limit=5](http://localhost:8000/api/customers?page=1&limit=5)
- **PowerShell**: `Invoke-RestMethod -Uri "http://localhost:8000/api/customers?page=1&limit=5"`
- **cURL**: `curl -G "http://localhost:8000/api/customers" --data-urlencode "page=1" --data-urlencode "limit=5"`
