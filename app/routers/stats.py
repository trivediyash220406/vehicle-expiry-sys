from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from datetime import date, timedelta

from app.database import get_db
from app.models import Vehicle, Challan

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    today = date.today().isoformat()
    month_start = date.today().replace(day=1).isoformat()

    total    = db.query(Vehicle).count()
    expired  = db.query(Vehicle).filter(Vehicle.expiry_date < today).count()
    valid    = total - expired
    expiring = db.query(Vehicle).filter(
        Vehicle.expiry_date >= today,
        Vehicle.expiry_date <= (date.today() + timedelta(days=30)).isoformat(),
    ).count()

    challans_today = db.query(Challan).filter(Challan.issue_date == today).count()
    challans_month = db.query(Challan).filter(Challan.issue_date >= month_start).count()
    total_challans = db.query(Challan).count()

    fine_agg = db.query(
        func.sum(case((Challan.paid == False, Challan.amount), else_=0)),
        func.sum(case((Challan.paid == True,  Challan.amount), else_=0)),
    ).one()
    pending_fine   = fine_agg[0] or 0
    collected_fine = fine_agg[1] or 0

    return {
        "total_vehicles":   total,
        "valid_vehicles":   valid,
        "expired_vehicles": expired,
        "expiring_soon":    expiring,
        "challans_today":   challans_today,
        "challans_month":   challans_month,
        "total_challans":   total_challans,
        "fine_pending":     pending_fine,
        "fine_collected":   collected_fine,
    }


@router.get("/challans-per-day")
def challans_per_day(days: int = 7, db: Session = Depends(get_db)):
    start = (date.today() - timedelta(days=days - 1)).isoformat()
    rows = (
        db.query(Challan.issue_date, func.count(Challan.id))
        .filter(Challan.issue_date >= start)
        .group_by(Challan.issue_date)
        .all()
    )
    counts = {r[0]: r[1] for r in rows}
    return [
        {"date": (date.today() - timedelta(days=i)).isoformat(),
         "count": counts.get((date.today() - timedelta(days=i)).isoformat(), 0)}
        for i in range(days - 1, -1, -1)
    ]


@router.get("/expiring-soon")
def expiring_soon(days: int = 30, db: Session = Depends(get_db)):
    today  = date.today().isoformat()
    future = (date.today() + timedelta(days=days)).isoformat()
    rows = db.query(Vehicle).filter(
        Vehicle.expiry_date >= today,
        Vehicle.expiry_date <= future,
    ).order_by(Vehicle.expiry_date).limit(20).all()
    return [
        {
            "plate_number": v.plate_number,
            "owner_name":   v.owner_name,
            "expiry_date":  v.expiry_date,
            "days_left":    (date.fromisoformat(v.expiry_date) - date.today()).days,
        }
        for v in rows
    ]
