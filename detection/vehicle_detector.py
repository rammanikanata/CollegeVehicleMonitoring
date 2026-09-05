from ultralytics import YOLO

from config import (
    VEHICLE_MODEL,
    VEHICLE_CONFIDENCE_THRESHOLD,
)


class VehicleDetector:
    """
    Detect and track only actual vehicles
    using YOLO + ByteTrack.
    """

    # COCO vehicle classes used by YOLOv8
    VEHICLE_CLASSES = {
        "car",
        "motorcycle",
        "bus",
        "truck",
    }

    def __init__(self):

        print("Loading Vehicle Detection Model...")

        self.model = YOLO(
            VEHICLE_MODEL
        )

        print(
            "Vehicle Detection Model Loaded!"
        )

        print(
            "Vehicle classes enabled:",
            ", ".join(
                sorted(
                    self.VEHICLE_CLASSES
                )
            )
        )


    def detect(self, frame):

        results = self.model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=VEHICLE_CONFIDENCE_THRESHOLD,
            verbose=False,
        )

        vehicles = []

        for result in results:

            if result.boxes is None:
                continue

            for box in result.boxes:

                confidence = float(
                    box.conf[0]
                )

                class_id = int(
                    box.cls[0]
                )

                vehicle_type = (
                    self.model.names[class_id]
                )

                # --------------------------------------------
                # IMPORTANT:
                # Ignore persons, mobile phones and
                # every non-vehicle object.
                # --------------------------------------------

                if vehicle_type not in self.VEHICLE_CLASSES:
                    continue

                # --------------------------------------------
                # Tracking ID
                # --------------------------------------------

                track_id = None

                if box.id is not None:

                    track_id = int(
                        box.id[0]
                    )

                # --------------------------------------------
                # Bounding box
                # --------------------------------------------

                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0]
                )

                # --------------------------------------------
                # Keep coordinates inside frame
                # --------------------------------------------

                frame_height, frame_width = (
                    frame.shape[:2]
                )

                x1_crop = max(
                    0,
                    x1
                )

                y1_crop = max(
                    0,
                    y1
                )

                x2_crop = min(
                    frame_width,
                    x2
                )

                y2_crop = min(
                    frame_height,
                    y2
                )

                # --------------------------------------------
                # Vehicle crop
                # --------------------------------------------

                vehicle_image = frame[
                    y1_crop:y2_crop,
                    x1_crop:x2_crop
                ]

                if (
                    vehicle_image is None
                    or vehicle_image.size == 0
                ):
                    continue

                # --------------------------------------------
                # Add vehicle
                # --------------------------------------------

                vehicles.append({

                    "track_id":
                        track_id,

                    "bbox":
                        (
                            x1,
                            y1,
                            x2,
                            y2
                        ),

                    "type":
                        vehicle_type,

                    "confidence":
                        confidence,

                    "image":
                        vehicle_image
                })

        return vehicles