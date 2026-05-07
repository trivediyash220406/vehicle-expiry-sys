import sqlite3
from datetime import date

DB_PATH = "vehicles.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            plate_number TEXT PRIMARY KEY,
            owner_name   TEXT NOT NULL,
            owner_email  TEXT NOT NULL,
            owner_phone  TEXT NOT NULL,
            expiry_date  TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS challans (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            plate_number TEXT NOT NULL,
            issue_date   TEXT NOT NULL,
            amount       INTEGER NOT NULL,
            reason       TEXT NOT NULL,
            sms_sent     INTEGER DEFAULT 0,
            email_sent   INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()
    print("Database initialised.")


def lookup_vehicle(plate_number: str) -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM vehicles WHERE plate_number = ?", (plate_number.upper(),))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "plate_number": row[0],
        "owner_name":   row[1],
        "owner_email":  row[2],
        "owner_phone":  row[3],
        "expiry_date":  row[4],
    }


def is_expired(vehicle: dict) -> bool:
    expiry = date.fromisoformat(vehicle["expiry_date"])
    return expiry < date.today()


def save_challan(plate_number: str, amount: int, reason: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO challans (plate_number, issue_date, amount, reason) VALUES (?, ?, ?, ?)",
        (plate_number.upper(), date.today().isoformat(), amount, reason),
    )
    challan_id = cur.lastrowid
    conn.commit()
    conn.close()
    return challan_id


def mark_notifications_sent(challan_id: int, sms: bool, email: bool):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE challans SET sms_sent = ?, email_sent = ? WHERE id = ?",
        (int(sms), int(email), challan_id),
    )
    conn.commit()
    conn.close()


def challan_issued_today(plate_number: str) -> bool:
    """Prevent duplicate challans for the same plate on the same day."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id FROM challans WHERE plate_number = ? AND issue_date = ?",
        (plate_number.upper(), date.today().isoformat()),
    )
    row = cur.fetchone()
    conn.close()
    return row is not None
