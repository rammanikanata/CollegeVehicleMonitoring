"""
=========================================
College Vehicle Monitoring System
Configuration File
=========================================
"""

# ==========================
# Camera Configuration
# ==========================
CAMERA_INDEX = 0
CAMERA_NAME = "Gate 1"

# ==========================
# YOLO Models
# ==========================
VEHICLE_MODEL = "models/yolov8n.pt"
PLATE_MODEL = "models/license_plate.pt"

# ==========================
# Detection Settings
# ==========================
CONFIDENCE_THRESHOLD = 0.50

# Vehicle classes to detect
VEHICLE_CLASSES = [
    "car",
    "bus",
    "truck",
    "motorcycle"
]

# ==========================
# OCR Configuration
# ==========================
OCR_LANGUAGE = ["en"]

# ==========================
# Database
# ==========================
DATABASE_PATH = "database/vehicle_data.db"

# ==========================
# Export Settings
# ==========================
EXPORT_FOLDER = "exports"

# ==========================
# Upload Folder
# ==========================
UPLOAD_FOLDER = "uploads"

# ==========================
# Image Settings
# ==========================
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# Bounding Box Colors (BGR)
VEHICLE_BOX_COLOR = (0, 255, 0)      # Green
PLATE_BOX_COLOR = (255, 0, 0)        # Blue

TEXT_COLOR = (255, 255, 255)

BOX_THICKNESS = 2
FONT_SCALE = 0.7