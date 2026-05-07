from database import lookup_vehicle, is_expired, save_challan, mark_notifications_sent, challan_issued_today
from notifier import notify_owner
from config import CHALLAN_AMOUNT


def process_plate(plate_number: str) -> dict:
    """
    Full pipeline for a detected plate:
    1. Look up vehicle in DB
    2. Check expiry
    3. Issue challan if expired (once per day)
    4. Notify owner via SMS + email
    Returns a status dict.
    """
    result = {"plate": plate_number, "status": "", "challan_id": None}

    vehicle = lookup_vehicle(plate_number)
    if not vehicle:
        result["status"] = "NOT_FOUND"
        return result

    if not is_expired(vehicle):
        result["status"] = "VALID"
        return result

    if challan_issued_today(plate_number):
        result["status"] = "ALREADY_CHALLAN_TODAY"
        return result

    # Issue challan
    reason = f"Vehicle registration expired on {vehicle['expiry_date']}"
    challan_id = save_challan(plate_number, CHALLAN_AMOUNT, reason)
    result["challan_id"] = challan_id

    print(f"\n[CHALLAN] Plate: {plate_number} | Owner: {vehicle['owner_name']} | Expiry: {vehicle['expiry_date']}")
    print(f"          Challan ID: {challan_id} | Amount: Rs.{CHALLAN_AMOUNT}")

    sms_ok, email_ok = notify_owner(vehicle, challan_id, CHALLAN_AMOUNT)
    mark_notifications_sent(challan_id, sms_ok, email_ok)

    result["status"] = "CHALLAN_ISSUED"
    return result
