import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import (
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER,
    EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_SMTP_HOST, EMAIL_SMTP_PORT,
)


def send_sms(to_number: str, message: str) -> bool:
    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        client.messages.create(body=message, from_=TWILIO_FROM_NUMBER, to=to_number)
        print(f"  SMS sent to {to_number}")
        return True
    except Exception as e:
        print(f"  SMS failed: {e}")
        return False


def send_email(to_email: str, subject: str, body: str) -> bool:
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = EMAIL_SENDER
        msg["To"] = to_email
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(EMAIL_SMTP_HOST, EMAIL_SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, to_email, msg.as_string())

        print(f"  Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"  Email failed: {e}")
        return False


def notify_owner(vehicle: dict, challan_id: int, amount: int) -> tuple[bool, bool]:
    plate = vehicle["plate_number"]
    name  = vehicle["owner_name"]
    expiry = vehicle["expiry_date"]

    sms_body = (
        f"Dear {name}, your vehicle ({plate}) registration expired on {expiry}. "
        f"A challan of Rs.{amount} (ID: {challan_id}) has been issued. "
        "Please renew your registration immediately to avoid further penalties."
    )

    email_subject = f"Challan Issued — Vehicle {plate} Registration Expired"
    email_body = f"""Dear {name},

This is to inform you that your vehicle with registration number {plate}
has an expired registration (Expiry Date: {expiry}).

A challan has been issued:
  Challan ID  : {challan_id}
  Fine Amount : Rs. {amount}
  Issue Date  : Today

Please visit your nearest RTO to renew your vehicle registration and
pay the challan at the earliest to avoid further legal action.

Regards,
Traffic Enforcement System
"""

    sms_ok   = send_sms(vehicle["owner_phone"], sms_body)
    email_ok = send_email(vehicle["owner_email"], email_subject, email_body)
    return sms_ok, email_ok
