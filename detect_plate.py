from ultralytics import YOLO
import cv2

# Load model
model = YOLO("models/license_plate_detector.pt")

# Load image
image = cv2.imread("car.jpg")

if image is None:
    print("❌ Image not found")
    exit()

# Run detection
results = model(image)[0]

# Draw boxes
for box in results.boxes:
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    conf = float(box.conf[0])

    if conf < 0.5:
        continue

    cv2.rectangle(image, (x1, y1), (x2, y2), (0,255,0), 2)
    cv2.putText(image, f"{conf:.2f}", (x1, y1-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

# Show result
cv2.imshow("Detected Plate", image)
cv2.waitKey(0)
cv2.destroyAllWindows()