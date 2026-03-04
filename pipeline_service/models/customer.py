from sqlalchemy import Column, String, Float, DateTime
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    address = Column(String)
    date_of_birth = Column(String)
    account_balance = Column(Float)
    created_at = Column(DateTime)

    # dlt metadata columns (required for dlt merge and mapping)
    _dlt_load_id = Column(String, nullable=True)
    _dlt_id = Column(String, nullable=True, unique=True)
