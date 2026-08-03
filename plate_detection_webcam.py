from ultralytics import YOLO
import cv2

# Load License Plate Model
model = YOLO("models/license_plate.pt")

# Open Webcam
cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    if not ret:
        print("Failed to capture frame")
        break

    # Detect License Plates
    results = model(frame)

    # Draw Bounding Boxes
    annotated_frame = results[0].plot()

    # Show Result
    cv2.imshow("License Plate Detection", annotated_frame)

    # Exit on Q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()