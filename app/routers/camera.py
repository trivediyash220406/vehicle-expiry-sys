from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import threading
import time
import cv2

from app.database import SessionLocal

router = APIRouter(prefix="/api/camera", tags=["camera"])


def _parse_source(src: str):
    """Return int for webcam index, str for IP/URL sources."""
    src = src.strip()
    if src.isdigit():
        return int(src)
    return src


class CameraManager:
    def __init__(self):
        self._cap: cv2.VideoCapture | None = None
        self._frame = None
        self._lock = threading.Lock()
        self._running = False
        self._source = None
        self._recent: list[dict] = []
        self._recent_lock = threading.Lock()
        self._error: str = ""

    def start(self, source) -> bool:
        if self._running:
            return True
        self._error = ""
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            self._error = f"Cannot open camera source: {source}"
            return False
        # For IP cameras, set buffer size low to reduce latency
        if isinstance(source, str):
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self._cap = cap
        self._source = source
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()
        return True

    def _loop(self):
        while self._running and self._cap:
            ok, frame = self._cap.read()
            if ok:
                with self._lock:
                    self._frame = frame
            else:
                time.sleep(0.1)

    def get_frame(self):
        with self._lock:
            return None if self._frame is None else self._frame.copy()

    def stop(self):
        self._running = False
        if self._cap:
            self._cap.release()
            self._cap = None
        self._frame = None

    def push_detection(self, d: dict):
        with self._recent_lock:
            self._recent.insert(0, d)
            self._recent = self._recent[:30]

    def get_recent(self) -> list[dict]:
        with self._recent_lock:
            return list(self._recent)

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def last_error(self) -> str:
        return self._error


cam = CameraManager()
_last_seen: dict[str, float] = {}


def _stream_frames():
    from services.plate_reader import detect_and_read, draw_detections
    from services.challan_service import process_detected_plate
    from app.config import get_settings

    settings = get_settings()
    frame_n = 0

    while True:
        frame = cam.get_frame()
        if frame is None:
            time.sleep(0.05)
            continue

        frame_n += 1
        if frame_n % 15 == 0:
            try:
                db = SessionLocal()
                detections = detect_and_read(frame)
                for d in detections:
                    plate = d["plate"]
                    now = time.time()
                    if now - _last_seen.get(plate, 0) < settings.CAMERA_COOLDOWN:
                        continue
                    _last_seen[plate] = now
                    result = process_detected_plate(plate, db)
                    status = result.get("status", "UNKNOWN")
                    color = (0, 0, 255) if status == "CHALLAN_ISSUED" else (0, 255, 0)
                    draw_detections(frame, [d], color=color)
                    cam.push_detection({
                        "plate":      plate,
                        "status":     status,
                        "challan_id": result.get("challan_id"),
                        "time":       time.strftime("%H:%M:%S"),
                    })
                db.close()
            except Exception as e:
                print(f"[Camera detection error] {e}")

        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        if ok:
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                   + buf.tobytes() + b"\r\n")


class SourceBody(BaseModel):
    source: str


@router.get("/stream")
def stream():
    from app.config import get_settings
    cam.start(_parse_source(get_settings().CAMERA_SOURCE))
    return StreamingResponse(_stream_frames(),
                             media_type="multipart/x-mixed-replace;boundary=frame")


@router.post("/start")
def start(body: SourceBody | None = None):
    from app.config import get_settings
    src = _parse_source(body.source if body else get_settings().CAMERA_SOURCE)
    ok = cam.start(src)
    return {"success": ok, "error": cam.last_error if not ok else ""}


@router.post("/stop")
def stop():
    cam.stop()
    return {"message": "Camera stopped"}


@router.get("/status")
def status():
    return {"running": cam.is_running}


@router.get("/config")
def config():
    from app.config import get_settings
    src = get_settings().CAMERA_SOURCE
    return {"source": src, "is_phone": src.strip() != "0" and not src.strip().isdigit()}


@router.get("/detections")
def detections():
    return cam.get_recent()
