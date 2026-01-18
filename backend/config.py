"""
Configuration settings for the Student Monitoring System
"""

# Server Configuration
HOST = "0.0.0.0"
PORT = 8000

# Vision Processing Configuration
MAX_FACES = 2
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

# Gaze Tracking Configuration
GAZE_AWAY_THRESHOLD = 4  # seconds
GAZE_HORIZONTAL_THRESHOLD = 0.5
GAZE_VERTICAL_THRESHOLD = 0.3

# Confusion Detection Configuration
EYEBROW_RAISE_THRESHOLD = 0.015
EYE_SQUINT_THRESHOLD = 0.15
SMILE_THRESHOLD = 0.02

# Frame Processing Configuration
FRAME_PROCESS_INTERVAL = 0.4  # seconds (400ms)
JPEG_QUALITY = 0.8

# Database Configuration
DATABASE_PATH = "monitoring_data.db"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FILE = "student_monitoring.log"
