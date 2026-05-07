import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import get_settings

settings = get_settings()


def send_sms(to: str, body: str) -> bool:
    if not settings.TWILIO_ACCOUNT_SID:
        print(f"  [SMS DISABLED] → {to}: {body[:80]}")
        return False
    try:
        from twilio.rest import Client
        Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN).messages.create(
            body=body, from_=settings.TWILIO_FROM_NUMBER, to=to
        )
        print(f"  SMS sent → {to}")
        return True
    except Exception as e:
        print(f"  SMS failed: {e}")
        return False


def send_email(to: str, subject: str, body: str) -> bool:
    if not settings.EMAIL_SENDER:
        print(f"  [EMAIL DISABLED] → {to}: {subject}")
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.EMAIL_SENDER
        msg["To"] = to
        msg.attach(MIMEText(body, "plain"))
        with smtplib.SMTP(settings.EMAIL_SMTP_HOST, settings.EMAIL_SMTP_PORT) as s:
            s.starttls()
            s.login(settings.EMAIL_SENDER, settings.EMAIL_PASSWORD)
            s.sendmail(settings.EMAIL_SENDER, to, msg.as_string())
        print(f"  Email sent → {to}")
        return True
    except Exception as e:
        print(f"  Email failed: {e}")
        return False


def notify_owner(vehicle, challan_id: int, amount: int) -> tuple[bool, bool]:
    plate  = vehicle.plate_number
    name   = vehicle.owner_name
    expiry = vehicle.expiry_date

    sms_text = (
        f"Dear {name}, your vehicle ({plate}) registration expired on {expiry}. "
        f"Challan #{challan_id} of Rs.{amount:,} issued. "
        "Renew at nearest RTO immediately to avoid further action."
    )

    email_subject = f"Traffic Challan Issued — Vehicle {plate}"
    email_body = f"""Dear {name},

Your vehicle ({plate}) has an EXPIRED registration (expired: {expiry}).

  Challan ID  : #{challan_id}
  Fine Amount : Rs. {amount:,}
  Issue Date  : Today

Please renew your registration at the nearest RTO and pay the challan
within 30 days to avoid legal action.

Regards,
Vehicle Expiry Enforcement System
"""
    sms_ok   = send_sms(vehicle.owner_phone, sms_text)
    email_ok = send_email(vehicle.owner_email, email_subject, email_body)
    return sms_ok, email_ok
