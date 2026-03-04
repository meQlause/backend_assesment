# Mock Server

Flask mock server for customer data.

## Setup

### Using Python

1. Install dependencies:
   pip install -r requirements.txt
2. Run the app:
   python app.py

### Using Docker

1. Build image:
   docker build -t mock-server .
2. Run container:
   docker run -p 5000:5000 mock-server

## Endpoints

### Health Check

GET /api/health
Response:
{
"status": "ok"
}

### Get All Customers

GET /api/customers?page=1&limit=10
Response:
{
"data": [...],
"total": 20,
"page": 1,
"limit": 10
}

### Get Customer by ID

GET /api/customers/{customer_id}
Response (Success):
{
"customer_id": "CUST-001",
"first_name": "John",
...
}
Response (Not Found):
{
"error": "404 Not Found"
}
