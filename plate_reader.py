import re
import cv2
import pytesseract
import numpy as np
from ultralytics import YOLO
from config import TESSERACT_CMD, YOLO_MODEL_PATH

pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = YOLO(YOLO_MODEL_PATH)
    return _model


def _clean_plate(text: str) -> str:
    text = re.sub(r"[^A-Z0-9]", "", text.upper())
    return text


def _preprocess_roi(roi: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    gray = cv2.bilateralFilter(gray, 9, 75, 75)
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return gray


def detect_and_read(frame: np.ndarray) -> list[dict]:
    """
    Detect license plates in a frame and OCR each one.
    Returns a list of dicts: {plate, confidence, bbox}
    """
    model = _get_model()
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

        processed = _preprocess_roi(roi)
        raw_text = pytesseract.image_to_string(
            processed,
            config="--psm 8 --oem 3 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
        )
        plate = _clean_plate(raw_text)

        if len(plate) >= 4:
            detections.append({
                "plate": plate,
                "confidence": conf,
                "bbox": (x1, y1, x2, y2),
            })

    return detections


def draw_detections(frame: np.ndarray, detections: list[dict], color=(0, 255, 0)) -> np.ndarray:
    for d in detections:
        x1, y1, x2, y2 = d["bbox"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        label = f"{d['plate']}  {d['confidence']:.2f}"
        cv2.putText(frame, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
    return frame
