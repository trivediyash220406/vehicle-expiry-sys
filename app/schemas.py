from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
import re


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class VehicleCreate(BaseModel):
    plate_number: str
    owner_name: str
    owner_email: str
    owner_phone: str
    expiry_date: str
    vehicle_type: str = "Car"

    @field_validator("plate_number")
    @classmethod
    def normalize_plate(cls, v: str) -> str:
        plate = re.sub(r"[\s\-]", "", v.upper())
        if len(plate) < 4:
            raise ValueError("Plate number must be at least 4 characters")
        if not re.match(r"^[A-Z0-9]+$", plate):
            raise ValueError("Plate number may only contain letters and digits")
        return plate

    @field_validator("owner_email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not _EMAIL_RE.match(v):
            raise ValueError("Invalid email address")
        return v

    @field_validator("expiry_date")
    @classmethod
    def validate_date(cls, v: str) -> str:
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        return v

    @field_validator("owner_phone")
    @classmethod
    def normalize_phone(cls, v: str) -> str:
        phone = re.sub(r"[\s\-\(\)]", "", v)
        if not re.match(r"^\+?[\d]{7,15}$", phone):
            raise ValueError("Invalid phone number (7–15 digits, optional leading +)")
        return phone

    @field_validator("owner_name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        name = v.strip()
        if len(name) < 2:
            raise ValueError("Owner name must be at least 2 characters")
        return name


class VehicleUpdate(BaseModel):
    owner_name:   Optional[str] = None
    owner_email:  Optional[str] = None
    owner_phone:  Optional[str] = None
    expiry_date:  Optional[str] = None
    vehicle_type: Optional[str] = None

    @field_validator("owner_email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip().lower()
        if not _EMAIL_RE.match(v):
            raise ValueError("Invalid email address")
        return v

    @field_validator("expiry_date")
    @classmethod
    def validate_date(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        return v

    @field_validator("owner_phone")
    @classmethod
    def normalize_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        phone = re.sub(r"[\s\-\(\)]", "", v)
        if not re.match(r"^\+?[\d]{7,15}$", phone):
            raise ValueError("Invalid phone number")
        return phone


class ChallanResponse(BaseModel):
    id:           int
    plate_number: str
    owner_name:   str
    owner_email:  str
    owner_phone:  str
    expiry_date:  str
    issue_date:   str
    amount:       int
    reason:       str
    sms_sent:     bool
    email_sent:   bool
    pdf_path:     Optional[str] = None
    paid:         bool
    created_at:   Optional[datetime] = None

    model_config = {"from_attributes": True}
