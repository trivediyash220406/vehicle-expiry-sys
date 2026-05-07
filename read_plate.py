import cv2
import pytesseract

# For Mac (important path)
pytesseract.pytesseract.tesseract_cmd = "/opt/homebrew/bin/tesseract"

# Load image
image = cv2.imread("car.jpg")

if image is None:
    print("❌ Image not found")
    exit()

# Convert to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Apply threshold (improves OCR)
gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

# Read text
text = pytesseract.image_to_string(gray)

print("Detected Text:")
print(text)