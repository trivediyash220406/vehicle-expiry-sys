from datetime import date
from sqlalchemy.orm import Session

from app.models import Vehicle, Challan
from app.config import get_settings
from services.notifier import notify_owner
from services.pdf_generator import generate_pdf

settings = get_settings()


def create_challan(vehicle: Vehicle, db: Session) -> dict:
    today = date.today().isoformat()

    existing = db.query(Challan).filter(
        Challan.plate_number == vehicle.plate_number,
        Challan.issue_date == today,
    ).first()
    if existing:
        return {"status": "ALREADY_CHALLAN_TODAY", "challan_id": existing.id,
                "plate": vehicle.plate_number}

    c = Challan(
        plate_number=vehicle.plate_number,
        owner_name=vehicle.owner_name,
        owner_email=vehicle.owner_email,
        owner_phone=vehicle.owner_phone,
        expiry_date=vehicle.expiry_date,
        issue_date=today,
        amount=settings.CHALLAN_AMOUNT,
        reason=f"Registration expired on {vehicle.expiry_date}",
    )
    db.add(c)
    db.commit()
    db.refresh(c)

    print(f"\n[CHALLAN] {vehicle.plate_number} | {vehicle.owner_name} | "
          f"Expiry: {vehicle.expiry_date} | ID: {c.id}")

    try:
        c.pdf_path = generate_pdf(c)
        db.commit()
    except Exception as e:
        print(f"  PDF error: {e}")

    sms_ok, email_ok = notify_owner(vehicle, c.id, settings.CHALLAN_AMOUNT)
    c.sms_sent   = sms_ok
    c.email_sent = email_ok
    db.commit()

    return {
        "status":     "CHALLAN_ISSUED",
        "challan_id": c.id,
        "plate":      vehicle.plate_number,
        "sms_sent":   sms_ok,
        "email_sent": email_ok,
    }


def process_detected_plate(plate_number: str, db: Session) -> dict:
    vehicle = db.query(Vehicle).filter(
        Vehicle.plate_number == plate_number.upper()
    ).first()

    if not vehicle:
        return {"plate": plate_number, "status": "NOT_FOUND"}

    if vehicle.expiry_date >= date.today().isoformat():
        return {"plate": plate_number, "status": "VALID"}

    return create_challan(vehicle, db)
