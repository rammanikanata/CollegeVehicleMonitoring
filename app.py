import cv2

from config import (
    CAMERA_INDEX,
    VEHICLE_BOX_COLOR,
    PLATE_BOX_COLOR,
    FONT_SCALE,
    BOX_THICKNESS,
)

from detection.vehicle_detector import VehicleDetector
from detection.plate_detector import PlateDetector


def main():

    print("=" * 50)
    print("College Vehicle Monitoring System")
    print("=" * 50)

    vehicle_detector = VehicleDetector()
    plate_detector = PlateDetector()

    cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap.isOpened():
        print("Cannot open camera")
        return

    print("Camera Started...")
    print("Press Q to Quit")

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        vehicles = vehicle_detector.detect(frame)

        for vehicle in vehicles:

            x1, y1, x2, y2 = vehicle["bbox"]

            vehicle_type = vehicle["type"]

            confidence = vehicle["confidence"]

            vehicle_image = vehicle["image"]

            # Draw vehicle
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS,
            )

            cv2.putText(
                frame,
                f"{vehicle_type} {confidence:.2f}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                FONT_SCALE,
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS,
            )

            # ----------------------------
            # Detect plates INSIDE vehicle
            # ----------------------------

            plates = plate_detector.detect(vehicle_image)

            for plate in plates:

                px1, py1, px2, py2 = plate["bbox"]

                plate_image = plate["image"]

                # Draw plate on cropped vehicle
                cv2.rectangle(
                    vehicle_image,
                    (px1, py1),
                    (px2, py2),
                    PLATE_BOX_COLOR,
                    2,
                )

                cv2.imshow("Detected Vehicle", vehicle_image)

                if plate_image is not None and plate_image.size != 0:
                    cv2.imshow("Detected Plate", plate_image)

        cv2.imshow("College Vehicle Monitoring System", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()