"""
main.py — Entry point for the Vehicle Expiry Enforcement System.

Controls:
  Q      - Quit
  SPACE  - Pause / Resume
  S      - Process a single still frame immediately (useful for testing)
"""
import cv2
import time
from database import init_db
from plate_reader import detect_and_read, draw_detections
from challan import process_plate

# How many seconds to wait before re-processing the same plate
COOLDOWN_SECONDS = 30


def run_camera(source=0):
    init_db()
    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print(f"ERROR: Cannot open camera / video source: {source}")
        return

    print("Camera started. Press Q to quit, SPACE to pause, S to process current frame.")

    last_seen: dict[str, float] = {}  # plate -> last process timestamp
    paused = False

    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print("Stream ended or frame read failed.")
                break

            detections = detect_and_read(frame)

            for d in detections:
                plate = d["plate"]
                now = time.time()

                if now - last_seen.get(plate, 0) < COOLDOWN_SECONDS:
                    continue  # still in cooldown, skip

                last_seen[plate] = now
                result = process_plate(plate)
                status = result["status"]

                if status == "CHALLAN_ISSUED":
                    color = (0, 0, 255)   # red  — expired, challan issued
                elif status == "VALID":
                    color = (0, 255, 0)   # green — valid registration
                else:
                    color = (0, 165, 255) # orange — not found / already done today

                draw_detections(frame, [d], color=color)
                print(f"Plate: {plate:<12}  Status: {status}  Challan: {result.get('challan_id', '-')}")

            cv2.imshow("Vehicle Expiry System", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord(" "):
            paused = not paused
            print("Paused." if paused else "Resumed.")
        elif key == ord("s") and paused:
            # Manually process the last frozen frame
            detections = detect_and_read(frame)
            for d in detections:
                result = process_plate(d["plate"])
                print(result)

    cap.release()
    cv2.destroyAllWindows()


def run_image(image_path: str):
    """Process a single image file (useful for testing without a camera)."""
    init_db()
    frame = cv2.imread(image_path)
    if frame is None:
        print(f"ERROR: Cannot load image: {image_path}")
        return

    detections = detect_and_read(frame)
    if not detections:
        print("No plates detected.")
        return

    for d in detections:
        print(f"\nDetected plate: {d['plate']} (confidence: {d['confidence']:.2f})")
        result = process_plate(d["plate"])
        print(f"Result: {result}")

    annotated = frame.copy()
    draw_detections(annotated, detections)
    cv2.imshow("Result", annotated)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg.isdigit():
            run_camera(int(arg))          # e.g. python main.py 0
        else:
            run_image(arg)                # e.g. python main.py car.jpg
    else:
        run_camera(0)                     # default: webcam index 0
