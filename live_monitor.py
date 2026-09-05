import cv2
import time
from collections import Counter

from config import (
    CAMERA_INDEX,
    VEHICLE_BOX_COLOR,
    PLATE_BOX_COLOR,
    FONT_SCALE,
    BOX_THICKNESS,
)

from detection.vehicle_detector import VehicleDetector
from detection.plate_detector import PlateDetector
from detection.ocr import OCRReader
from detection.utils import process_plate_text

from database.db import (
    initialize_database,
    get_bus_by_vehicle_number,
    find_closest_bus,
    record_vehicle_in,
    record_vehicle_out,
    get_open_vehicle_log,
)


# ============================================================
# SETTINGS
# ============================================================

MAX_OCR_HISTORY = 5
MIN_OCR_CONFIDENCE = 0.40
MIN_CONFIRMATIONS = 3
LOOKUP_COOLDOWN = 2
FUZZY_MATCH_THRESHOLD = 0.80

GATE_LINE_POSITION = 0.60
MIN_CROSSING_MOVEMENT = 8

DOWNWARD_DIRECTION = "IN"
UPWARD_DIRECTION = "OUT"


# ============================================================
# VEHICLE CENTER
# ============================================================

def get_vehicle_center(bbox):

    x1, y1, x2, y2 = bbox

    center_x = int((x1 + x2) / 2)
    center_y = int((y1 + y2) / 2)

    return center_x, center_y


# ============================================================
# GATE CROSSING
# ============================================================

def check_line_crossing(previous_y, current_y, line_y):

    if previous_y is None:
        return None

    movement = current_y - previous_y

    # Moving DOWN = IN

    if (
        previous_y < line_y
        and current_y >= line_y
        and movement >= MIN_CROSSING_MOVEMENT
    ):
        return DOWNWARD_DIRECTION

    # Moving UP = OUT

    if (
        previous_y > line_y
        and current_y <= line_y
        and abs(movement) >= MIN_CROSSING_MOVEMENT
    ):
        return UPWARD_DIRECTION

    return None


# ============================================================
# LIVE MONITOR
# ============================================================

class LiveMonitor:

    def __init__(self):

        print("=" * 60)
        print("Starting Live Monitoring System")
        print("=" * 60)

        # ----------------------------------------------------
        # Load AI models
        # ----------------------------------------------------

        print("Loading Vehicle Detector...")
        self.vehicle_detector = VehicleDetector()

        print("Loading Plate Detector...")
        self.plate_detector = PlateDetector()

        print("Loading OCR...")
        self.ocr = OCRReader()

        print("All AI models loaded successfully!")

        # ----------------------------------------------------
        # Database
        # ----------------------------------------------------

        initialize_database()

        print("Database initialized successfully!")

        # ----------------------------------------------------
        # Vehicle tracking states
        # ----------------------------------------------------

        self.vehicle_states = {}

        # ----------------------------------------------------
        # Camera
        # ----------------------------------------------------

        self.cap = cv2.VideoCapture(CAMERA_INDEX)

        if not self.cap.isOpened():

            print("ERROR: Cannot open camera.")

            self.cap = None

            self.camera_connected = False

        else:

            print("Camera connected successfully!")

            self.camera_connected = True

        # ----------------------------------------------------
        # Current monitoring information
        # ----------------------------------------------------

        self.current_vehicle = {
            "track_id": None,
            "vehicle_type": None,
            "vehicle_number": None,
            "bus_number": None,
            "confidence": 0.0,
            "ocr_confidence": 0.0,
            "confirmations": 0,
            "status": "WAITING",
            "direction": None,
        }

        self.last_event = {
            "vehicle_number": None,
            "bus_number": None,
            "direction": None,
            "time": None,
        }

        self.running = True


    # ========================================================
    # PROCESS FRAME
    # ========================================================

    def process_frame(self):

        if self.cap is None:

            return None

        ret, frame = self.cap.read()

        if not ret:

            print("Failed to capture frame.")

            self.camera_connected = False

            return None

        self.camera_connected = True

        current_time = time.time()

        frame_height, frame_width = frame.shape[:2]

        # ----------------------------------------------------
        # Gate line
        # ----------------------------------------------------

        gate_line_y = int(
            frame_height * GATE_LINE_POSITION
        )

        cv2.line(
            frame,
            (0, gate_line_y),
            (frame_width, gate_line_y),
            (255, 255, 0),
            3
        )

        cv2.putText(
            frame,
            "GATE",
            (20, gate_line_y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        # ----------------------------------------------------
        # Vehicle detection
        # ----------------------------------------------------

        try:

            vehicles = self.vehicle_detector.detect(frame)

        except Exception as error:

            print("Vehicle detection error:", error)

            return frame

        # ----------------------------------------------------
        # Process vehicles
        # ----------------------------------------------------

        for vehicle in vehicles:

            track_id = vehicle.get("track_id")

            if track_id is None:
                continue

            x1, y1, x2, y2 = vehicle["bbox"]

            vehicle_type = vehicle["type"]
            vehicle_confidence = vehicle["confidence"]
            vehicle_image = vehicle["image"]

            center_x, center_y = get_vehicle_center(
                vehicle["bbox"]
            )

            # ------------------------------------------------
            # Create state
            # ------------------------------------------------

            if track_id not in self.vehicle_states:

                self.vehicle_states[track_id] = {

                    "ocr_history": [],

                    "matched_history": [],

                    "plate": None,

                    "bus_number": None,

                    "vehicle_number": None,

                    "vehicle_type": vehicle_type,

                    "confirmed": False,

                    "confirmations": 0,

                    "last_lookup_time": 0,

                    "last_seen": current_time,

                    "previous_center_y": center_y,

                    "last_crossing": None,

                    "ocr_confidence": 0.0,
                }

            state = self.vehicle_states[track_id]

            state["last_seen"] = current_time

            # ------------------------------------------------
            # Vehicle box
            # ------------------------------------------------

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS
            )

            cv2.putText(
                frame,
                f"{vehicle_type} {vehicle_confidence:.2f}",
                (
                    x1,
                    max(y1 - 10, 20)
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                FONT_SCALE,
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS
            )

            # ------------------------------------------------
            # Track ID
            # ------------------------------------------------

            cv2.putText(
                frame,
                f"ID: {track_id}",
                (
                    x1,
                    min(
                        y2 + 20,
                        frame_height - 10
                    )
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                VEHICLE_BOX_COLOR,
                2
            )

            # ------------------------------------------------
            # Center point
            # ------------------------------------------------

            cv2.circle(
                frame,
                (center_x, center_y),
                5,
                (0, 255, 255),
                -1
            )

            # ------------------------------------------------
            # Plate detection
            # ------------------------------------------------

            try:

                plates = self.plate_detector.detect(
                    vehicle_image
                )

            except Exception as error:

                print("Plate detection error:", error)

                plates = []

            # ------------------------------------------------
            # Process plates
            # ------------------------------------------------

            for plate in plates:

                px1, py1, px2, py2 = plate["bbox"]

                plate_image = plate["image"]

                plate_confidence = plate["confidence"]

                if (
                    plate_image is None
                    or plate_image.size == 0
                ):
                    continue

                # ------------------------------------------------
                # Plate box
                # ------------------------------------------------

                cv2.rectangle(
                    vehicle_image,
                    (px1, py1),
                    (px2, py2),
                    PLATE_BOX_COLOR,
                    2
                )

                # ------------------------------------------------
                # OCR
                # ------------------------------------------------

                try:

                    raw_plate_text, ocr_confidence = (
                        self.ocr.read(
                            plate_image
                        )
                    )

                except Exception as error:

                    print(
                        "OCR Error:",
                        error
                    )

                    continue

                state["ocr_confidence"] = (
                    ocr_confidence
                )

                # ------------------------------------------------
                # OCR validation
                # ------------------------------------------------

                if (
                    not raw_plate_text
                    or
                    ocr_confidence
                    < MIN_OCR_CONFIDENCE
                ):
                    continue

                # ------------------------------------------------
                # Clean OCR
                # ------------------------------------------------

                plate_text = process_plate_text(
                    raw_plate_text
                )

                if not plate_text:

                    continue

                # ------------------------------------------------
                # OCR history
                # ------------------------------------------------

                history = state[
                    "ocr_history"
                ]

                history.append(
                    plate_text
                )

                if len(history) > MAX_OCR_HISTORY:

                    history.pop(0)

                # ------------------------------------------------
                # Best OCR
                # ------------------------------------------------

                counts = Counter(history)

                best_plate, best_count = (
                    counts.most_common(1)[0]
                )

                state["plate"] = best_plate

                # ------------------------------------------------
                # Database lookup
                # ------------------------------------------------

                if (
                    current_time
                    -
                    state["last_lookup_time"]
                    >= LOOKUP_COOLDOWN
                ):

                    state[
                        "last_lookup_time"
                    ] = current_time

                    # --------------------------------------------
                    # Exact match
                    # --------------------------------------------

                    bus = (
                        get_bus_by_vehicle_number(
                            best_plate
                        )
                    )

                    match_score = 1.0

                    # --------------------------------------------
                    # Fuzzy match
                    # --------------------------------------------

                    if bus is None:

                        fuzzy_result = (
                            find_closest_bus(
                                best_plate,
                                minimum_similarity=(
                                    FUZZY_MATCH_THRESHOLD
                                )
                            )
                        )

                        if fuzzy_result:

                            bus = fuzzy_result[
                                "bus"
                            ]

                            match_score = (
                                fuzzy_result[
                                    "score"
                                ]
                            )

                    # --------------------------------------------
                    # Registered vehicle found
                    # --------------------------------------------

                    if bus:

                        registered_plate = (
                            bus[
                                "vehicle_number"
                            ]
                        )

                        confirmation_history = (
                            state.get(
                                "matched_history",
                                []
                            )
                        )

                        confirmation_history.append(
                            registered_plate
                        )

                        if (
                            len(
                                confirmation_history
                            )
                            > MAX_OCR_HISTORY
                        ):

                            confirmation_history.pop(0)

                        state[
                            "matched_history"
                        ] = (
                            confirmation_history
                        )

                        matched_counts = Counter(
                            confirmation_history
                        )

                        (
                            confirmed_plate,
                            confirmation_count
                        ) = (
                            matched_counts.most_common(
                                1
                            )[0]
                        )

                        state[
                            "vehicle_number"
                        ] = confirmed_plate

                        state[
                            "plate"
                        ] = confirmed_plate

                        state[
                            "bus_number"
                        ] = bus[
                            "bus_number"
                        ]

                        state[
                            "vehicle_type"
                        ] = bus[
                            "vehicle_type"
                        ]

                        state[
                            "confirmations"
                        ] = confirmation_count

                        if (
                            confirmation_count
                            >= MIN_CONFIRMATIONS
                        ):

                            state[
                                "confirmed"
                            ] = True

                        print(
                            "BUS FOUND:",
                            bus["bus_number"],
                            bus["vehicle_number"],
                            f"Score: {match_score:.2f}",
                            f"Confirmations: {confirmation_count}"
                        )

                # ------------------------------------------------
                # Display vehicle number
                # ------------------------------------------------

                if state["vehicle_number"]:

                    cv2.putText(
                        vehicle_image,
                        state[
                            "vehicle_number"
                        ],
                        (
                            px1,
                            py2 + 25
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

                # ------------------------------------------------
                # Display bus number
                # ------------------------------------------------

                if state["bus_number"]:

                    cv2.putText(
                        vehicle_image,
                        f"Bus No: {state['bus_number']}",
                        (
                            px1,
                            py2 + 55
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                # ------------------------------------------------
                # Display confirmation
                # ------------------------------------------------

                cv2.putText(
                    vehicle_image,
                    f"Confirm: {state['confirmations']}",
                    (
                        px1,
                        py2 + 85
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 0),
                    2
                )

            # ====================================================
            # CHECK GATE CROSSING
            # ====================================================

            previous_y = state[
                "previous_center_y"
            ]

            direction = check_line_crossing(
                previous_y,
                center_y,
                gate_line_y
            )

            state[
                "previous_center_y"
            ] = center_y

            # ====================================================
            # VEHICLE CROSSED GATE
            # ====================================================

            if (
                direction is not None
                and
                state["confirmed"]
                and
                state["vehicle_number"]
            ):

                vehicle_number = (
                    state[
                        "vehicle_number"
                    ]
                )

                bus_number = (
                    state[
                        "bus_number"
                    ]
                )

                # Prevent duplicate crossing
                if (
                    state[
                        "last_crossing"
                    ]
                    == direction
                ):

                    continue

                state[
                    "last_crossing"
                ] = direction

                # =================================================
                # IN
                # =================================================

                if direction == "IN":

                    open_log = (
                        get_open_vehicle_log(
                            vehicle_number
                        )
                    )

                    if open_log is None:

                        try:

                            result = (
                                record_vehicle_in(
                                    vehicle_number,
                                    state[
                                        "vehicle_type"
                                    ]
                                )
                            )

                            self.last_event = {
                                "vehicle_number":
                                    vehicle_number,

                                "bus_number":
                                    bus_number,

                                "direction":
                                    "IN",

                                "time":
                                    result["time_in"],
                            }

                            print(
                                "VEHICLE IN RECORDED:",
                                vehicle_number
                            )

                        except Exception as error:

                            print(
                                "Database IN Error:",
                                error
                            )

                # =================================================
                # OUT
                # =================================================

                elif direction == "OUT":

                    open_log = (
                        get_open_vehicle_log(
                            vehicle_number
                        )
                    )

                    if open_log is not None:

                        try:

                            result = (
                                record_vehicle_out(
                                    vehicle_number
                                )
                            )

                            self.last_event = {
                                "vehicle_number":
                                    vehicle_number,

                                "bus_number":
                                    bus_number,

                                "direction":
                                    "OUT",

                                "time":
                                    result["time_out"],
                            }

                            print(
                                "VEHICLE OUT RECORDED:",
                                vehicle_number
                            )

                        except Exception as error:

                            print(
                                "Database OUT Error:",
                                error
                            )

            # ====================================================
            # CURRENT VEHICLE INFORMATION
            # ====================================================

            if state["confirmed"]:

                self.current_vehicle = {

                    "track_id":
                        track_id,

                    "vehicle_type":
                        state["vehicle_type"],

                    "vehicle_number":
                        state["vehicle_number"],

                    "bus_number":
                        state["bus_number"],

                    "confidence":
                        vehicle_confidence,

                    "ocr_confidence":
                        state["ocr_confidence"],

                    "confirmations":
                        state["confirmations"],

                    "status":
                        (
                            "IN"
                            if state["last_crossing"] == "IN"
                            else
                            "OUT"
                            if state["last_crossing"] == "OUT"
                            else
                            "DETECTED"
                        ),

                    "direction":
                        state["last_crossing"],
                }

        # ========================================================
        # REMOVE OLD TRACK STATES
        # ========================================================

        for track_id, state in list(
            self.vehicle_states.items()
        ):

            time_missing = (
                current_time
                -
                state["last_seen"]
            )

            if time_missing >= 10:

                del self.vehicle_states[
                    track_id
                ]

        # ========================================================
        # STATUS TEXT ON CAMERA
        # ========================================================

        cv2.putText(
            frame,
            "LIVE MONITORING",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 0),
            2
        )

        return frame


    # ========================================================
    # GENERATE MJPEG FRAME
    # ========================================================

    def get_jpeg_frame(self):

        frame = self.process_frame()

        if frame is None:

            return None

        success, encoded = cv2.imencode(
            ".jpg",
            frame
        )

        if not success:

            return None

        return encoded.tobytes()


    # ========================================================
    # GET STATUS
    # ========================================================

    def get_status(self):

        return {

            "camera_connected":
                self.camera_connected,

            "ai_loaded":
                True,

            "database_connected":
                True,

            "current_vehicle":
                self.current_vehicle,

            "last_event":
                self.last_event,

            "active_tracks":
                len(
                    self.vehicle_states
                ),
        }


    # ========================================================
    # STOP CAMERA
    # ========================================================

    def stop(self):

        self.running = False

        if self.cap is not None:

            self.cap.release()

            self.cap = None

        print(
            "Live monitoring camera stopped."
        )