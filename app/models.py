from sqlalchemy import Column, String, Integer, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    plate_number = Column(String, primary_key=True, index=True)
    owner_name   = Column(String, nullable=False)
    owner_email  = Column(String, nullable=False)
    owner_phone  = Column(String, nullable=False)
    expiry_date  = Column(String, nullable=False)   # ISO: YYYY-MM-DD
    vehicle_type = Column(String, default="Car")
    created_at   = Column(DateTime(timezone=True), server_default=func.now())


class Challan(Base):
    __tablename__ = "challans"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    plate_number = Column(String, nullable=False, index=True)
    owner_name   = Column(String, nullable=False)
    owner_email  = Column(String, nullable=False)
    owner_phone  = Column(String, nullable=False)
    expiry_date  = Column(String, nullable=False)
    issue_date   = Column(String, nullable=False)
    amount       = Column(Integer, nullable=False)
    reason       = Column(String, nullable=False)
    sms_sent     = Column(Boolean, default=False)
    email_sent   = Column(Boolean, default=False)
    pdf_path     = Column(String, nullable=True)
    paid         = Column(Boolean, default=False)
    created_at   = Column(DateTime(timezone=True), server_default=func.now())
