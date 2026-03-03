# Backend Developer Technical Assessment

A data pipeline with 3 Docker services: Flask (Mock Server), FastAPI (Pipeline), and PostgreSQL.

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## How to Run

1. **Start Services**

   ```bash
   docker-compose up -d --build
   ```

2. **Verify Mock Server**

   ```bash
   curl http://localhost:5000/api/customers?page=1&limit=5
   ```

3. **Ingest Data (dlt pipeline)**

   ```bash
   curl -X POST http://localhost:8000/api/ingest
   ```

4. **Query Ingested Data**
   ```bash
   curl "http://localhost:8000/api/customers?page=1&limit=5"
   ```
