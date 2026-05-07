from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.database import get_db
from app.models import Challan, Vehicle

router = APIRouter(prefix="/api/challans", tags=["challans"])


def _row(c: Challan) -> dict:
    return {
        "id":           c.id,
        "plate_number": c.plate_number,
        "owner_name":   c.owner_name,
        "owner_email":  c.owner_email,
        "owner_phone":  c.owner_phone,
        "expiry_date":  c.expiry_date,
        "issue_date":   c.issue_date,
        "amount":       c.amount,
        "reason":       c.reason,
        "sms_sent":     c.sms_sent,
        "email_sent":   c.email_sent,
        "pdf_path":     c.pdf_path,
        "paid":         c.paid,
        "created_at":   c.created_at.isoformat() if c.created_at else None,
    }


@router.get("/")
def list_challans(
    plate:     Optional[str] = None,
    date_from: Optional[str] = None,
    date_to:   Optional[str] = None,
    paid:      Optional[bool] = None,
    skip: int = 0, limit: int = 200,
    db: Session = Depends(get_db),
):
    q = db.query(Challan)
    if plate:
        q = q.filter(Challan.plate_number.ilike(f"%{plate.upper()}%"))
    if date_from:
        q = q.filter(Challan.issue_date >= date_from)
    if date_to:
        q = q.filter(Challan.issue_date <= date_to)
    if paid is not None:
        q = q.filter(Challan.paid == paid)
    rows = q.order_by(Challan.id.desc()).offset(skip).limit(limit).all()
    return [_row(c) for c in rows]


@router.post("/issue/{plate_number}")
def issue_challan(plate_number: str, db: Session = Depends(get_db)):
    from services.challan_service import create_challan
    plate = plate_number.upper()
    v = db.query(Vehicle).filter(Vehicle.plate_number == plate).first()
    if not v:
        raise HTTPException(404, "Vehicle not found")
    if v.expiry_date >= date.today().isoformat():
        raise HTTPException(400, "Registration is still valid")
    return create_challan(v, db)


@router.patch("/{challan_id}/mark-paid")
def mark_paid(challan_id: int, db: Session = Depends(get_db)):
    c = db.query(Challan).filter(Challan.id == challan_id).first()
    if not c:
        raise HTTPException(404, "Challan not found")
    c.paid = True
    db.commit()
    return {"message": "Marked as paid"}


@router.get("/{challan_id}/pdf")
def download_pdf(challan_id: int, db: Session = Depends(get_db)):
    c = db.query(Challan).filter(Challan.id == challan_id).first()
    if not c:
        raise HTTPException(404, "Challan not found")
    if not c.pdf_path:
        from services.pdf_generator import generate_pdf
        c.pdf_path = generate_pdf(c)
        db.commit()
    return FileResponse(c.pdf_path, media_type="application/pdf",
                        filename=f"challan_{challan_id}.pdf")


@router.delete("/{challan_id}")
def delete_challan(challan_id: int, db: Session = Depends(get_db)):
    c = db.query(Challan).filter(Challan.id == challan_id).first()
    if not c:
        raise HTTPException(404, "Challan not found")
    db.delete(c)
    db.commit()
    return {"message": "Deleted"}
