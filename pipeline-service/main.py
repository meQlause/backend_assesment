import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import models.customer as models
import database
from sqlalchemy.dialects.postgresql import insert
from services.ingestion import run_ingestion, initialize_schema
from database import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    models.Base.metadata.create_all(bind=engine)
    try:
        initialize_schema()
    except Exception as e:
        print(f"[startup] schema initialization failed: {e}")
    yield

app = FastAPI(title="Pipeline Service", lifespan=lifespan)

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL")

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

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

@app.get("/api/customers/{id}")
def get_customer(id: str, db: Session = Depends(database.get_db)):
    customer = db.query(models.Customer).filter(models.Customer.customer_id == id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="404 Not Found")
    return customer
