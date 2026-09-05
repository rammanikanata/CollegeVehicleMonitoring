# ==========================================
# College Vehicle Monitoring System
# Configuration File
# ==========================================


# ==========================================
# CAMERA SETTINGS
# ==========================================

# Default webcam
CAMERA_INDEX = 0


# ==========================================
# VEHICLE DETECTION SETTINGS
# ==========================================

# YOLO vehicle detection model
VEHICLE_MODEL = "models/yolov8n.pt"

# Minimum confidence for vehicle detection
VEHICLE_CONFIDENCE_THRESHOLD = 0.40


# ==========================================
# LICENSE PLATE DETECTION SETTINGS
# ==========================================

# YOLO license plate model
PLATE_MODEL = "models/license_plate.pt"

# Minimum confidence for license plate detection
CONFIDENCE_THRESHOLD = 0.40


# ==========================================
# OCR SETTINGS
# ==========================================

# EasyOCR language
#
# English is enough for Indian vehicle
# registration plates because the plates
# contain English letters and numbers.
#
OCR_LANGUAGE = ["en"]


# ==========================================
# DISPLAY SETTINGS
# ==========================================

# Vehicle bounding-box color
# BGR format
VEHICLE_BOX_COLOR = (0, 255, 0)

# License plate bounding-box color
# BGR format
PLATE_BOX_COLOR = (255, 0, 0)

# Text size
FONT_SCALE = 0.6

# Bounding-box thickness
BOX_THICKNESS = 2


# ==========================================
# OCR FILTERING
# ==========================================

# Minimum OCR confidence
MIN_OCR_CONFIDENCE = 0.40


# ==========================================
# TRACKING SETTINGS
# ==========================================

# How many frames a tracked vehicle can
# temporarily disappear before we consider
# the track lost.
TRACK_BUFFER = 30

# Minimum confidence for tracking
TRACK_CONFIDENCE = 0.40


# ==========================================
# OCR HISTORY SETTINGS
# ==========================================

# Number of recent OCR readings maintained
# for each tracked vehicle.
OCR_HISTORY_SIZE = 5


# ==========================================
# DATABASE SETTINGS
# ==========================================

DATABASE_PATH = "database/vehicle_data.db"


# ==========================================
# VEHICLE LOG SETTINGS
# ==========================================

# Time in seconds used to prevent repeated
# processing of the same vehicle.
LOG_COOLDOWN = 30