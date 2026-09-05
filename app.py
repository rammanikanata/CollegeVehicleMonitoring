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

# ------------------------------------------------------------
# VIRTUAL GATE LINE
# ------------------------------------------------------------
#
# 0.60 means the line is at 60% of camera height.
#
# Vehicle moving:
#
# TOP
#   ↓
#   ↓  = IN
#   ↓
# ----------- GATE LINE
#
#   ↑
#   ↑  = OUT
#   ↑
# BOTTOM
#
# If your camera is positioned in the opposite direction,
# change the direction settings below.
# ------------------------------------------------------------

GATE_LINE_POSITION = 0.60

# Minimum movement in pixels before considering
# that a vehicle has crossed the line.
MIN_CROSSING_MOVEMENT = 8

# ------------------------------------------------------------
# Direction configuration
# ------------------------------------------------------------

DOWNWARD_DIRECTION = "IN"

UPWARD_DIRECTION = "OUT"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_vehicle_center(bbox):

    x1, y1, x2, y2 = bbox

    center_x = int(
        (x1 + x2) / 2
    )

    center_y = int(
        (y1 + y2) / 2
    )

    return center_x, center_y


def check_line_crossing(
    previous_y,
    current_y,
    line_y
):

    if previous_y is None:
        return None

    movement = (
        current_y - previous_y
    )

    # --------------------------------------------------------
    # Moving DOWN
    # --------------------------------------------------------

    if (
        previous_y < line_y
        and
        current_y >= line_y
        and
        movement >= MIN_CROSSING_MOVEMENT
    ):

        return DOWNWARD_DIRECTION

    # --------------------------------------------------------
    # Moving UP
    # --------------------------------------------------------

    if (
        previous_y > line_y
        and
        current_y <= line_y
        and
        abs(movement) >= MIN_CROSSING_MOVEMENT
    ):

        return UPWARD_DIRECTION

    return None


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 60)
    print("College Vehicle Monitoring System")
    print("=" * 60)

    # ========================================================
    # LOAD MODELS
    # ========================================================

    print("Loading Vehicle Detector...")
    vehicle_detector = VehicleDetector()

    print("Loading Plate Detector...")
    plate_detector = PlateDetector()

    print("Loading OCR...")
    ocr = OCRReader()

    print("All AI models loaded successfully!")

    # ========================================================
    # DATABASE
    # ========================================================

    initialize_database()

    # ========================================================
    # VEHICLE STATES
    # ========================================================

    vehicle_states = {}

    # Structure:
    #
    # track_id:
    #
    # {
    #     "ocr_history": [],
    #
    #     "plate": None,
    #
    #     "bus_number": None,
    #
    #     "vehicle_number": None,
    #
    #     "vehicle_type": None,
    #
    #     "confirmed": False,
    #
    #     "confirmations": 0,
    #
    #     "last_lookup_time": 0,
    #
    #     "last_seen": time,
    #
    #     "previous_center_y": None,
    #
    #     "last_crossing": None
    # }

    # ========================================================
    # CAMERA
    # ========================================================

    cap = cv2.VideoCapture(
        CAMERA_INDEX
    )

    if not cap.isOpened():

        print(
            "ERROR: Cannot open camera."
        )

        return

    print("Camera Started...")
    print("Press 'Q' to Quit")

    # ========================================================
    # MAIN LOOP
    # ========================================================

    while True:

        ret, frame = cap.read()

        if not ret:

            print(
                "Failed to capture frame."
            )

            break

        current_time = time.time()

        frame_height, frame_width = (
            frame.shape[:2]
        )

        # ====================================================
        # GATE LINE
        # ====================================================

        gate_line_y = int(
            frame_height
            * GATE_LINE_POSITION
        )

        cv2.line(
            frame,
            (0, gate_line_y),
            (frame_width, gate_line_y),
            (255, 255, 0),
            3
        )

        cv2.line(
            frame,
            (0, gate_line_y),
            (frame_width, gate_line_y),
            (255, 255, 0),
            3
        )

        # ====================================================
        # VEHICLE DETECTION + TRACKING
        # ====================================================

        vehicles = vehicle_detector.detect(
            frame
        )

        # ====================================================
        # PROCESS EACH VEHICLE
        # ====================================================

        for vehicle in vehicles:

            track_id = vehicle.get(
                "track_id"
            )

            # ------------------------------------------------
            # Real tracking ID required
            # ------------------------------------------------

            if track_id is None:

                continue

            x1, y1, x2, y2 = (
                vehicle["bbox"]
            )

            vehicle_type = (
                vehicle["type"]
            )

            vehicle_confidence = (
                vehicle["confidence"]
            )

            vehicle_image = (
                vehicle["image"]
            )

            # =================================================
            # CENTER POINT
            # =================================================

            center_x, center_y = (
                get_vehicle_center(
                    vehicle["bbox"]
                )
            )

            # =================================================
            # CREATE TRACK STATE
            # =================================================

            if track_id not in vehicle_states:

                vehicle_states[
                    track_id
                ] = {

                    "ocr_history": [],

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
                }

            state = vehicle_states[
                track_id
            ]

            # ------------------------------------------------
            # Update last seen
            # ------------------------------------------------

            state[
                "last_seen"
            ] = current_time

            # =================================================
            # VEHICLE BOX
            # =================================================

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS
            )

            cv2.putText(
                frame,
                (
                    f"{vehicle_type} "
                    f"{vehicle_confidence:.2f}"
                ),
                (
                    x1,
                    max(
                        y1 - 10,
                        20
                    )
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                FONT_SCALE,
                VEHICLE_BOX_COLOR,
                BOX_THICKNESS
            )

            # =================================================
            # TRACK ID
            # =================================================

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

            # =================================================
            # CENTER POINT
            # =================================================

            cv2.circle(
                frame,
                (
                    center_x,
                    center_y
                ),
                5,
                (0, 255, 255),
                -1
            )

            # =================================================
            # PLATE DETECTION
            # =================================================

            plates = plate_detector.detect(
                vehicle_image
            )

            for plate in plates:

                px1, py1, px2, py2 = (
                    plate["bbox"]
                )

                plate_image = (
                    plate["image"]
                )

                plate_confidence = (
                    plate["confidence"]
                )

                # ------------------------------------------------
                # Validate plate image
                # ------------------------------------------------

                if (
                    plate_image is None
                    or
                    plate_image.size == 0
                ):

                    continue

                # =================================================
                # DRAW PLATE BOX
                # =================================================

                cv2.rectangle(
                    vehicle_image,
                    (px1, py1),
                    (px2, py2),
                    PLATE_BOX_COLOR,
                    2
                )

                # =================================================
                # OCR
                # =================================================

                try:

                    raw_plate_text, ocr_confidence = (
                        ocr.read(
                            plate_image
                        )
                    )

                except Exception as error:

                    print(
                        "OCR Error:",
                        error
                    )

                    continue

                # =================================================
                # OCR CONFIDENCE
                # =================================================

                if (
                    not raw_plate_text
                    or
                    ocr_confidence
                    < MIN_OCR_CONFIDENCE
                ):

                    continue

                # =================================================
                # CLEAN OCR
                # =================================================

                plate_text = (
                    process_plate_text(
                        raw_plate_text
                    )
                )

                if not plate_text:

                    print(
                        "Rejected incomplete/invalid OCR:",
                        raw_plate_text
                    )

                    continue

                # =================================================
                # OCR HISTORY
                # =================================================

                history = state[
                    "ocr_history"
                ]

                history.append(
                    plate_text
                )

                if (
                    len(history)
                    > MAX_OCR_HISTORY
                ):

                    history.pop(0)

                # =================================================
                # BEST OCR
                # =================================================

                counts = Counter(
                    history
                )

                best_plate, best_count = (
                    counts.most_common(1)[0]
                )

                state[
                    "plate"
                ] = best_plate

                # =================================================
                # DATABASE LOOKUP
                # =================================================

                if (
                    current_time
                    -
                    state[
                        "last_lookup_time"
                    ]
                    >= LOOKUP_COOLDOWN
                ):

                    state[
                        "last_lookup_time"
                    ] = current_time

                    # --------------------------------------------
                    # EXACT MATCH
                    # --------------------------------------------

                    bus = (
                        get_bus_by_vehicle_number(
                            best_plate
                        )
                    )

                    match_score = 1.0

                    # --------------------------------------------
                    # FUZZY MATCH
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

                            print()
                            print(
                                "================================"
                            )

                            print(
                                "FUZZY MATCH"
                            )

                            print(
                                "OCR Plate:",
                                best_plate
                            )

                            print(
                                "Registered Plate:",
                                bus[
                                    "vehicle_number"
                                ]
                            )

                            print(
                                "Similarity:",
                                f"{match_score:.2f}"
                            )

                            print(
                                "================================"
                            )

                    # =================================================
                    # BUS FOUND
                    # =================================================

                    if bus:

                        registered_plate = (
                            bus[
                                "vehicle_number"
                            ]
                        )

                        # --------------------------------------------
                        # IMPORTANT:
                        #
                        # Store the REGISTERED plate in OCR history.
                        #
                        # This means:
                        #
                        # MH72AD3456
                        # MA12AB3456
                        # MH12AB3456
                        #
                        # can all resolve to:
                        #
                        # MH12AB3456
                        #
                        # and contribute toward confirmation.
                        # --------------------------------------------

                        if (
                            len(history) > 0
                        ):

                            confirmation_history = (
                                state.get(
                                    "matched_history",
                                    []
                                )
                            )

                        else:

                            confirmation_history = []

                        confirmation_history.append(
                            registered_plate
                        )

                        if (
                            len(
                                confirmation_history
                            )
                            > MAX_OCR_HISTORY
                        ):

                            confirmation_history.pop(
                                0
                            )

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
                        ] = (
                            confirmed_plate
                        )

                        state[
                            "plate"
                        ] = (
                            confirmed_plate
                        )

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
                        ] = (
                            confirmation_count
                        )

                        # --------------------------------------------
                        # CONFIRMED
                        # --------------------------------------------

                        if (
                            confirmation_count
                            >= MIN_CONFIRMATIONS
                        ):

                            state[
                                "confirmed"
                            ] = True

                        # =================================================
                        # BUS OUTPUT
                        # =================================================

                        print()
                        print(
                            "================================"
                        )

                        print(
                            "BUS FOUND"
                        )

                        print(
                            "Track ID:",
                            track_id
                        )

                        print(
                            "Bus Number:",
                            bus[
                                "bus_number"
                            ]
                        )

                        print(
                            "Vehicle Number:",
                            bus[
                                "vehicle_number"
                            ]
                        )

                        print(
                            "Vehicle Type:",
                            bus[
                                "vehicle_type"
                            ]
                        )

                        print(
                            "Match Score:",
                            f"{match_score:.2f}"
                        )

                        print(
                            "OCR Confirmations:",
                            confirmation_count
                        )

                        print(
                            "================================"
                        )

                        print()

                    else:

                        print(
                            "Unknown vehicle:",
                            best_plate
                        )

                # =================================================
                # DISPLAY PLATE
                # =================================================

                if state[
                    "vehicle_number"
                ]:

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

                # =================================================
                # DISPLAY BUS NUMBER
                # =================================================

                if state[
                    "bus_number"
                ]:

                    cv2.putText(
                        vehicle_image,
                        (
                            f"Bus No: "
                            f"{state['bus_number']}"
                        ),
                        (
                            px1,
                            py2 + 55
                        ),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                # =================================================
                # DISPLAY CONFIRMATION
                # =================================================

                cv2.putText(
                    vehicle_image,
                    (
                        f"Confirm: "
                        f"{state['confirmations']}"
                    ),
                    (
                        px1,
                        py2 + 85
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 0),
                    2
                )

            # =================================================
            # CHECK GATE CROSSING
            # =================================================

            previous_y = state[
                "previous_center_y"
            ]

            direction = (
                check_line_crossing(
                    previous_y,
                    center_y,
                    gate_line_y
                )
            )

            # Update center position
            state[
                "previous_center_y"
            ] = center_y

            # =================================================
            # VEHICLE CROSSED GATE
            # =================================================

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
                # events for the same track.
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
                # ENTER
                # =================================================

                if direction == "IN":

                    print()
                    print(
                        "################################"
                    )

                    print(
                        "GATE CROSSING: IN"
                    )

                    print(
                        "Track ID:",
                        track_id
                    )

                    print(
                        "Bus Number:",
                        bus_number
                    )

                    print(
                        "Vehicle Number:",
                        vehicle_number
                    )

                    # --------------------------------------------
                    # Check existing open record
                    # --------------------------------------------

                    open_log = (
                        get_open_vehicle_log(
                            vehicle_number
                        )
                    )

                    if open_log is None:

                        result = (
                            record_vehicle_in(
                                vehicle_number,
                                vehicle_type
                            )
                        )

                        print(
                            "VEHICLE IN RECORDED"
                        )

                        print(
                            "Date:",
                            result[
                                "date"
                            ]
                        )

                        print(
                            "Time In:",
                            result[
                                "time_in"
                            ]
                        )

                        print(
                            "Status:",
                            result[
                                "status"
                            ]
                        )

                    else:

                        print(
                            "Vehicle already has "
                            "an open IN record."
                        )

                    print(
                        "################################"
                    )

                    print()

                # =================================================
                # EXIT
                # =================================================

                elif direction == "OUT":

                    print()
                    print(
                        "################################"
                    )

                    print(
                        "GATE CROSSING: OUT"
                    )

                    print(
                        "Track ID:",
                        track_id
                    )

                    print(
                        "Bus Number:",
                        bus_number
                    )

                    print(
                        "Vehicle Number:",
                        vehicle_number
                    )

                    # --------------------------------------------
                    # Check open record
                    # --------------------------------------------

                    open_log = (
                        get_open_vehicle_log(
                            vehicle_number
                        )
                    )

                    if open_log is not None:

                        result = (
                            record_vehicle_out(
                                vehicle_number
                            )
                        )

                        print(
                            "VEHICLE OUT RECORDED"
                        )

                        print(
                            "Vehicle Number:",
                            result[
                                "vehicle_number"
                            ]
                        )

                        print(
                            "Time Out:",
                            result[
                                "time_out"
                            ]
                        )

                        print(
                            "Status:",
                            result[
                                "status"
                            ]
                        )

                    else:

                        print(
                            "No open IN record found."
                        )

                        print(
                            "OUT record not created."
                        )

                    print(
                        "################################"
                    )

                    print()

            # =================================================
            # SHOW VEHICLE
            # =================================================

            cv2.imshow(
                "Detected Vehicle",
                vehicle_image
            )

        # ========================================================
        # REMOVE OLD TRACK STATES
        # ========================================================

        for track_id, state in list(
            vehicle_states.items()
        ):

            time_missing = (
                current_time
                -
                state[
                    "last_seen"
                ]
            )

            # We remove the temporary YOLO track
            # after 10 seconds.
            #
            # The DATABASE remains the source
            # of truth for whether the vehicle
            # currently has an open IN record.

            if time_missing >= 10:

                print(
                    "Track expired:",
                    track_id
                )

                del vehicle_states[
                    track_id
                ]

        # ========================================================
        # MAIN CAMERA WINDOW
        # ========================================================

        cv2.imshow(
            "College Vehicle Monitoring System",
            frame
        )

        # ========================================================
        # QUIT
        # ========================================================

        key = (
            cv2.waitKey(1)
            & 0xFF
        )

        if key == ord("q"):

            break

    # ========================================================
    # CLEANUP
    # ========================================================

    cap.release()

    cv2.destroyAllWindows()

    print(
        "Camera stopped."
    )

    print(
        "College Vehicle Monitoring System closed."
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    main()