import dlt
import httpx
import os
from sqlalchemy.orm import Session

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL")
DATABASE_URL = os.getenv("DATABASE_URL")

@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
def fetch_customers():
    page = 1
    limit = 10
    
    with httpx.Client() as client:
        while True:
            response = client.get(f"{MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}")
            response.raise_for_status()
            data = response.json()
            customers = data.get("data", [])
            total = data.get("total", 0)
            
            if not customers:
                break
                
            # use lazy evaluation to yield customers one by one
            for customer in customers:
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
    info = pipeline.run(fetch_customers(), table_name="customers", write_disposition="merge")
    
    # Calculate total records processed using dlt's internal metrics
    total_records = 0

    # Count rows that have been ingested with metrics
    if hasattr(info, 'metrics') and info.metrics:
        for metrics_list in info.metrics.values():
            for metric in metrics_list:
                total_records += metric.get('counts', {}).get('rows', 0)
    
    # Fallback: if "metrics" is not available
    if total_records == 0:
        trace = pipeline.last_trace
        if trace and trace.last_extract_info:
            # Sum up items from the last extraction
            for metrics in trace.last_extract_info.metrics.values():
                for m in metrics:
                    total_records += m.get('counts', {}).get('items', 0)

    return total_records
