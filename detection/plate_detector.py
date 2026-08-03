from ultralytics import YOLO

from config import (
    PLATE_MODEL,
    CONFIDENCE_THRESHOLD,
)


class PlateDetector:
    """
    Detect license plates inside a cropped vehicle image.
    """

    def __init__(self):
        print("Loading Plate Detection Model...")
        self.model = YOLO(PLATE_MODEL)
        print("Plate Detection Model Loaded!")

    def detect(self, vehicle_image):

        detections = []

        results = self.model(vehicle_image, verbose=False)

        for result in results:

            for box in result.boxes:

                confidence = float(box.conf[0])

                if confidence < CONFIDENCE_THRESHOLD:
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Crop only the license plate
                plate_image = vehicle_image[y1:y2, x1:x2]

                detections.append({
                    "bbox": (x1, y1, x2, y2),
                    "confidence": confidence,
                    "image": plate_image
                })

        return detections