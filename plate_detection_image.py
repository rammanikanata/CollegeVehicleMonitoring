from ultralytics import YOLO
import cv2

# Load the License Plate Detection Model
model = YOLO("models/license_plate.pt")

# Load the image
image = cv2.imread("images/car.jpg")

# Run detection
results = model(image)

# Draw detections on the image
annotated_image = results[0].plot()

# Show the result
cv2.imshow("License Plate Detection", annotated_image)

# Save the result
cv2.imwrite("outputs/result.jpg", annotated_image)

print("Detection completed!")
print("Saved to: outputs/result.jpg")

cv2.waitKey(0)
cv2.destroyAllWindows()