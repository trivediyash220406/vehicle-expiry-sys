from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./vehicles.db"

    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_NUMBER: str = ""

    EMAIL_SENDER: str = ""
    EMAIL_PASSWORD: str = ""
    EMAIL_SMTP_HOST: str = "smtp.gmail.com"
    EMAIL_SMTP_PORT: int = 587

    TESSERACT_CMD: str = "/opt/homebrew/bin/tesseract"
    YOLO_MODEL_PATH: str = "models/license_plate_detector.pt"
    CHALLAN_AMOUNT: int = 2000
    CAMERA_SOURCE: str = "0"   # "0" = laptop webcam, or phone URL like "http://192.168.1.x:8080/video"
    CAMERA_COOLDOWN: int = 30

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache()
def get_settings() -> Settings:
    return Settings()
