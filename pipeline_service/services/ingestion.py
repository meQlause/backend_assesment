import dlt
import httpx
import os
from sqlalchemy.orm import Session

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL")
DATABASE_URL = os.getenv("DATABASE_URL")

# Global counter for the current process
_RECORDS_FETCHED = 0

@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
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
                _RECORDS_FETCHED += 1
                yield customer
            
            if page * limit >= total:
                break
            page += 1

def run_ingestion():
    pipeline = dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination="postgres",
        dataset_name="public",
    )
    
    # Run the pipeline
    pipeline.run(fetch_customers(), table_name="customers", write_disposition="merge")

    return _RECORDS_FETCHED
