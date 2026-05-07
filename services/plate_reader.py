import re
import os
import cv2
import numpy as np
import pytesseract
from app.config import get_settings

settings = get_settings()
pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD

_model = None


def _load_model():
    global _model
    if _model is not None:
        return _model
    if os.path.exists(settings.YOLO_MODEL_PATH):
        from ultralytics import YOLO
        _model = YOLO(settings.YOLO_MODEL_PATH)
    else:
        _model = "NONE"
    return _model


def _clean(text: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", text.upper())


def _preprocess(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    _, gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return gray


def _ocr(img: np.ndarray) -> str:
    processed = _preprocess(img)
    raw = pytesseract.image_to_string(
        processed,
        config="--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    )
    return _clean(raw)


def detect_and_read(frame: np.ndarray) -> list[dict]:
    model = _load_model()

    if model == "NONE":
        plate = _ocr(frame)
        if len(plate) >= 4:
            h, w = frame.shape[:2]
            return [{"plate": plate, "confidence": 0.5, "bbox": (0, 0, w, h)}]
        return []

    results = model(frame, verbose=False)[0]
    detections = []
    for box in results.boxes:
        conf = float(box.conf[0])
        if conf < 0.5:
            continue
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        roi = frame[y1:y2, x1:x2]
        if roi.size == 0:
            continue
        plate = _ocr(roi)
        if len(plate) >= 4:
            detections.append({"plate": plate, "confidence": conf,
                                "bbox": (x1, y1, x2, y2)})
    return detections


def draw_detections(frame: np.ndarray, detections: list[dict],
                    color=(0, 255, 0)) -> np.ndarray:
    for d in detections:
        x1, y1, x2, y2 = d["bbox"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, f"{d['plate']} {d['confidence']:.2f}",
                    (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return frame
