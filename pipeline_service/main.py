import os
import httpx
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import models.customer as models
import database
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

from services.ingestion import run_ingestion

@app.post("/api/ingest")
async def ingest_data(db: Session = Depends(database.get_db)):
    try:
        records_processed = run_ingestion()
        return {"status": "success", "records_processed": records_processed}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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
