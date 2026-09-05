import cv2
from detection.ocr import OCRReader

# Load OCR
ocr = OCRReader()

# Load a test image
image = cv2.imread("images/car.jpg")

# Read text
text = ocr.read(image)

print("Detected Text:", text)