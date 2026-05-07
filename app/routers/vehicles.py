from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.database import get_db
from app.models import Vehicle
from app.schemas import VehicleCreate, VehicleUpdate

router = APIRouter(prefix="/api/vehicles", tags=["vehicles"])


def _vehicle_dict(v: Vehicle) -> dict:
    today = date.today().isoformat()
    expiry = date.fromisoformat(v.expiry_date)
    days_left = (expiry - date.today()).days
    return {
        "plate_number": v.plate_number,
        "owner_name":   v.owner_name,
        "owner_email":  v.owner_email,
        "owner_phone":  v.owner_phone,
        "expiry_date":  v.expiry_date,
        "vehicle_type": v.vehicle_type,
        "is_expired":   v.expiry_date < today,
        "days_left":    days_left,
        "created_at":   v.created_at.isoformat() if v.created_at else None,
    }


@router.get("/")
def list_vehicles(
    search:       Optional[str] = None,
    expired_only: bool = False,
    skip:         int  = 0,
    limit:        int  = 200,
    db: Session = Depends(get_db),
):
    q = db.query(Vehicle)
    if search:
        term = f"%{search.upper()}%"
        q = q.filter(
            Vehicle.plate_number.ilike(term) | Vehicle.owner_name.ilike(f"%{search}%")
        )
    today = date.today().isoformat()
    if expired_only:
        q = q.filter(Vehicle.expiry_date < today)
    vehicles = q.order_by(Vehicle.plate_number).offset(skip).limit(limit).all()
    return [_vehicle_dict(v) for v in vehicles]


@router.post("/", status_code=201)
def create_vehicle(body: VehicleCreate, db: Session = Depends(get_db)):
    plate = body.plate_number.upper().replace(" ", "")
    if db.query(Vehicle).filter(Vehicle.plate_number == plate).first():
        raise HTTPException(400, "Vehicle already registered")
    db.add(Vehicle(
        plate_number=plate,
        owner_name=body.owner_name,
        owner_email=body.owner_email,
        owner_phone=body.owner_phone,
        expiry_date=body.expiry_date,
        vehicle_type=body.vehicle_type,
    ))
    db.commit()
    return {"message": "Vehicle registered", "plate_number": plate}


@router.get("/{plate_number}")
def get_vehicle(plate_number: str, db: Session = Depends(get_db)):
    v = db.query(Vehicle).filter(Vehicle.plate_number == plate_number.upper()).first()
    if not v:
        raise HTTPException(404, "Vehicle not found")
    return _vehicle_dict(v)


@router.put("/{plate_number}")
def update_vehicle(plate_number: str, body: VehicleUpdate, db: Session = Depends(get_db)):
    v = db.query(Vehicle).filter(Vehicle.plate_number == plate_number.upper()).first()
    if not v:
        raise HTTPException(404, "Vehicle not found")
    for k, val in body.model_dump(exclude_none=True).items():
        setattr(v, k, val)
    db.commit()
    return {"message": "Updated", "vehicle": _vehicle_dict(v)}


@router.delete("/{plate_number}")
def delete_vehicle(plate_number: str, db: Session = Depends(get_db)):
    v = db.query(Vehicle).filter(Vehicle.plate_number == plate_number.upper()).first()
    if not v:
        raise HTTPException(404, "Vehicle not found")
    db.delete(v)
    db.commit()
    return {"message": "Deleted"}
