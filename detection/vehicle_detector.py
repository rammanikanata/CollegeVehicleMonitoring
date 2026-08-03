from ultralytics import YOLO

from config import (
    VEHICLE_MODEL,
    VEHICLE_CLASSES,
    CONFIDENCE_THRESHOLD,
)


class VehicleDetector:
    """
    Detect vehicles using the YOLOv8 model.
    """

    def __init__(self):
        print("Loading Vehicle Detection Model...")
        self.model = YOLO(VEHICLE_MODEL)
        print("Vehicle Detection Model Loaded!")

    def detect(self, frame):
        """
        Detect vehicles in the given frame.

        Returns:
            List of dictionaries containing:
                - type
                - confidence
                - bbox
                - image (cropped vehicle)
        """

        detections = []

        results = self.model(frame, verbose=False)

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]
                confidence = float(box.conf[0])

                # Ignore non-vehicle objects
                if class_name not in VEHICLE_CLASSES:
                    continue

                # Ignore low confidence detections
                if confidence < CONFIDENCE_THRESHOLD:
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Crop vehicle image
                vehicle_image = frame[y1:y2, x1:x2]

                detections.append({
                    "type": class_name,
                    "confidence": confidence,
                    "bbox": (x1, y1, x2, y2),
                    "image": vehicle_image
                })

        return detections