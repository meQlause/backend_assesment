from sqlalchemy import Column, String, Numeric, DateTime, Date
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(String(50), primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    phone = Column(String(20))
    address = Column(String)
    date_of_birth = Column(Date)
    account_balance = Column(Numeric(15, 2))
    created_at = Column(DateTime)

    # dlt metadata columns (required for dlt merge and mapping)
    _dlt_load_id = Column(String, nullable=True)
    _dlt_id = Column(String, nullable=True, unique=True)
