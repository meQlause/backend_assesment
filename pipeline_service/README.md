# Pipeline Service

FastAPI service for ingesting customer data from a mock server and storing it in PostgreSQL.

## Setup

### Environment Variables

- DB_USER: Database user 
- DB_PASSWORD: Database password 
- DB_HOST: Database host 
- DB_PORT: Database port 
- DB_NAME: Database name 
- MOCK_SERVER_URL: URL of the mock server

### Running with Python

1. Install dependencies:
   pip install -r requirements.txt
2. Run the application:
   uvicorn main:app --reload

### Running with Docker

1. Build the image:
   docker build -t pipeline-service .
2. Run the container:
   docker run -p 8000:8000 --env-file .env pipeline-service

## Endpoints

### Ingest Data

POST /api/ingest
Fetches all data from the mock server (handling pagination) and upserts it into PostgreSQL.

Response:
{
"status": "success",
"records_processed": 20
}

### Get Customers

GET /api/customers?page=1&limit=10
Retrieves paginated customer data from PostgreSQL.

### Get Customer by ID

GET /api/customers/{id}
Retrieves a single customer by ID from PostgreSQL.
Returns 404 if not found.
