import os
import httpx
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .database import models, database
from sqlalchemy.dialects.postgresql import insert
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables on startup
    models.Base.metadata.create_all(bind=database.engine)
    yield

app = FastAPI(title="Pipeline Service", lifespan=lifespan)

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL")

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

async def fetch_customers_page(client: httpx.AsyncClient, page: int, limit: int = 10):
    url = f"{MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}"
    response = await client.get(url)
    response.raise_for_status()
    return response.json()

@app.post("/api/ingest")
async def ingest_data(db: Session = Depends(database.get_db)):
    records_processed = 0
    page = 1
    limit = 10
    
    # use with statement to ensure the client is closed properly (avoid resource leak)
    async with httpx.AsyncClient() as client:
        while True:
            try:
                data = await fetch_customers_page(client, page, limit)
                customers = data.get("data", [])
                total = data.get("total", 0)
                
                if not customers:
                    break
                
                for cust_data in customers:
                    created_at = datetime.fromisoformat(cust_data['created_at'].replace('Z', '+00:00'))
                    
                    # Native PostgreSQL Upsert (ON CONFLICT DO UPDATE instead of using python logic)
                    stmt = insert(models.Customer).values(
                        customer_id=cust_data['customer_id'],
                        first_name=cust_data['first_name'],
                        last_name=cust_data['last_name'],
                        email=cust_data['email'],
                        phone=cust_data['phone'],
                        address=cust_data['address'],
                        date_of_birth=cust_data['date_of_birth'],
                        account_balance=cust_data['account_balance'],
                        created_at=created_at
                    )
                    
                    stmt = stmt.on_conflict_do_update(
                        index_elements=['customer_id'],
                        set_={
                            'first_name': stmt.excluded.first_name,
                            'last_name': stmt.excluded.last_name,
                            'email': stmt.excluded.email,
                            'phone': stmt.excluded.phone,
                            'address': stmt.excluded.address,
                            'date_of_birth': stmt.excluded.date_of_birth,
                            'account_balance': stmt.excluded.account_balance,
                            'created_at': stmt.excluded.created_at
                        }
                    )
                    
                    db.execute(stmt)
                    records_processed += 1
                
                db.commit()
                
                if page * limit >= total:
                    break
                
                page += 1
                
            except Exception as e:
                # Handle the exception by rolling back the transaction
                db.rollback()
                raise HTTPException(status_code=500, detail=str(e))
                
    return {"status": "success", "records_processed": records_processed}

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    db: Session = Depends(database.get_db)
):
    offset = (page - 1) * limit
    total = db.query(models.Customer).count()
    items = db.query(models.Customer).offset(offset).limit(limit).all()
    
    return {
        "data": items,
        "total": total,
        "page": page,
        "limit": limit
    }

@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(database.get_db)):
    customer = db.query(models.Customer).filter(models.Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="404 Not Found")
    return customer
