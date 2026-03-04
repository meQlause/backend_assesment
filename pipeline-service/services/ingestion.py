import dlt
import httpx
import os
from datetime import date, datetime

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL")
DATABASE_URL = os.getenv("DATABASE_URL")

# Global counter for the current process
_RECORDS_FETCHED = 0

@dlt.resource(
    name="customers",
    write_disposition="merge",
    primary_key="customer_id",
    columns=[
        {"name": "customer_id",     "data_type": "text"},
        {"name": "first_name",      "data_type": "text"},
        {"name": "last_name",       "data_type": "text"},
        {"name": "email",           "data_type": "text"},
        {"name": "phone",           "data_type": "text"},
        {"name": "address",         "data_type": "text"},
        {"name": "date_of_birth",   "data_type": "date"},
        {"name": "account_balance", "data_type": "decimal"},
        {"name": "created_at",      "data_type": "timestamp"},
    ],
)
def fetch_customers():
    global _RECORDS_FETCHED
    _RECORDS_FETCHED = 0
    page = 1
    limit = 10
    
    with httpx.Client() as client:
        while True:
            url = f"{MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}"
            response = client.get(url)
            response.raise_for_status()
            data = response.json()
            customers = data.get("data", [])
            total = data.get("total", 0)
            
            if not customers:
                break
                
            for customer in customers:
                raw_dob = customer.get("date_of_birth")
                if raw_dob:
                    try:
                        customer["date_of_birth"] = date.fromisoformat(raw_dob)
                    except (ValueError, TypeError):
                        customer["date_of_birth"] = None

                raw_ca = customer.get("created_at")
                if raw_ca:
                    try:
                        customer["created_at"] = datetime.fromisoformat(raw_ca)
                    except (ValueError, TypeError):
                        customer["created_at"] = None

                _RECORDS_FETCHED += 1
                yield customer
            
            if page * limit >= total:
                break
            page += 1

def _make_pipeline():
    return dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination="postgres",
        dataset_name="public",
    )

def initialize_schema():
    pipeline = _make_pipeline()

    @dlt.resource(
        name="customers",
        write_disposition="merge",
        primary_key="customer_id",
        columns=[
            {"name": "customer_id",     "data_type": "text"},
            {"name": "first_name",      "data_type": "text"},
            {"name": "last_name",       "data_type": "text"},
            {"name": "email",           "data_type": "text"},
            {"name": "phone",           "data_type": "text"},
            {"name": "address",         "data_type": "text"},
            {"name": "date_of_birth",   "data_type": "date"},
            {"name": "account_balance", "data_type": "decimal"},
            {"name": "created_at",      "data_type": "timestamp"},
        ],
    )
    def _empty():
        return iter([])

    pipeline.run(_empty(), table_name="customers", write_disposition="merge")

def run_ingestion():
    pipeline = _make_pipeline()
    pipeline.run(fetch_customers(), table_name="customers", write_disposition="merge")
    return _RECORDS_FETCHED
