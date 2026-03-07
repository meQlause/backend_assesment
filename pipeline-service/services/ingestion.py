import dlt
import httpx
from datetime import date, datetime

import config

CUSTOMER_COLUMNS = [
    {"name": "customer_id",     "data_type": "text"},
    {"name": "first_name",      "data_type": "text"},
    {"name": "last_name",       "data_type": "text"},
    {"name": "email",           "data_type": "text"},
    {"name": "phone",           "data_type": "text"},
    {"name": "address",         "data_type": "text"},
    {"name": "date_of_birth",   "data_type": "date"},
    {"name": "account_balance", "data_type": "decimal"},
    {"name": "created_at",      "data_type": "timestamp"},
]


def _parse_customer_dates(customer: dict) -> dict:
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

    return customer


@dlt.resource(
    name="customers",
    write_disposition="merge",
    primary_key="customer_id",
    columns=CUSTOMER_COLUMNS,
)
def fetch_customers():
    records_fetched = 0
    page = 1
    limit = 10

    # use "with" to close connection automatically
    with httpx.Client() as client:
        while True:
            url = f"{config.MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}"
            response = client.get(url)
            response.raise_for_status()
            data = response.json()
            customers = data.get("data", [])
            total = data.get("total", 0)

            if not customers:
                break

            for customer in customers:
                _parse_customer_dates(customer)
                records_fetched += 1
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
        columns=CUSTOMER_COLUMNS,
    )
    def _empty():
        return iter([])

    pipeline.run(_empty(), table_name="customers", write_disposition="merge")


def run_ingestion() -> int:
    pipeline = _make_pipeline()
    records_fetched = 0

    def _counted_fetch():
        nonlocal records_fetched
        for customer in fetch_customers():
            records_fetched += 1
            yield customer

    pipeline.run(_counted_fetch(), table_name="customers", write_disposition="merge")
    return records_fetched
