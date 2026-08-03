from ultralytics import YOLO
import cv2
import easyocr

# Load License Plate Detection Model
model = YOLO("models/license_plate.pt")

# Initialize EasyOCR
reader = easyocr.Reader(['en'])

# Open Webcam
cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        print("Failed to capture frame")
        break

    # Detect license plates
    results = model(frame)

    for result in results:

        boxes = result.boxes

        for box in boxes:

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Draw rectangle
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

            # Crop plate
            plate = frame[y1:y2, x1:x2]

            # OCR
            text = reader.readtext(plate)

            plate_text = ""

            if len(text) > 0:
                plate_text = text[0][1]

            # Show detected text
            cv2.putText(
                frame,
                plate_text,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0,255,0),
                2
            )

    cv2.imshow("Number Plate Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()