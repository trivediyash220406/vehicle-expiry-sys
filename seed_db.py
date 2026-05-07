"""
Run once to populate the DB with sample vehicles.
  python seed_db.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import engine, Base, SessionLocal
from app.models import Vehicle

VEHICLES = [
    # plate,         name,               email,                   phone,           expiry     — 3 expired, 3 valid
    ("MH12AB1234", "Rahul Sharma",     "rahul@example.com",     "+919876543210", "2023-12-31"),
    ("DL4CAF5678", "Priya Singh",      "priya@example.com",     "+919123456789", "2026-06-30"),
    ("KA05MN9012", "Arun Kumar",       "arun@example.com",      "+918765432109", "2024-01-15"),
    ("GJ01BC3456", "Neha Patel",       "neha@example.com",      "+917654321098", "2026-11-20"),
    ("TN09XY7890", "Suresh Raj",       "suresh@example.com",    "+916543210987", "2024-03-01"),
    ("UP32KD2345", "Amit Verma",       "amit@example.com",      "+915432109876", "2025-04-10"),  # expiring soon
    ("RJ14CG8765", "Kavita Joshi",     "kavita@example.com",    "+914321098765", "2026-01-01"),
    ("MH43XZ5566", "Sanjay Gupta",     "sanjay@example.com",    "+913210987654", "2023-07-20"),  # expired
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    added = 0
    for plate, name, email, phone, expiry in VEHICLES:
        if not db.query(Vehicle).filter(Vehicle.plate_number == plate).first():
            db.add(Vehicle(plate_number=plate, owner_name=name, owner_email=email,
                           owner_phone=phone, expiry_date=expiry))
            added += 1
    db.commit()
    db.close()
    print(f"Seeded {added} new vehicles ({len(VEHICLES) - added} already existed).")


if __name__ == "__main__":
    seed()
