"""
Configuration file for Emotion Detection System
Customize these settings based on your needs
"""

# ===== DETECTION SETTINGS =====
# Choose detection method: 'fer', 'deepface', or 'mediapipe'
DETECTION_METHOD = 'deepface'

# Use MTCNN for better face detection (slower but more accurate)
USE_MTCNN = True

# Minimum confidence threshold (0.0 to 1.0)
CONFIDENCE_THRESHOLD = 0.5

# ===== CAMERA SETTINGS =====
# Camera index (0 for default webcam, 1 for external)
CAMERA_INDEX = 0

# Frame rate (FPS)
FPS = 30

# Resolution (width, height)
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# ===== VIRTUAL CAMERA SETTINGS =====
VIRTUAL_CAMERA_NAME = "EmotionDetectionCam"
VIRTUAL_CAMERA_FPS = 30

# ===== DISPLAY SETTINGS =====
# Show bounding boxes around faces
SHOW_BOUNDING_BOX = True

# Show confidence scores
SHOW_CONFIDENCE = True

# Box color (B, G, R)
BOX_COLOR = (0, 255, 0)  # Green

# Text color (B, G, R)
TEXT_COLOR = (0, 255, 0)  # Green

# Box thickness
BOX_THICKNESS = 2

# Font scale
FONT_SCALE = 0.9

# Font thickness
FONT_THICKNESS = 2

# ===== EMOTION COLORS =====
# Custom colors for each emotion (B, G, R)
EMOTION_COLORS = {
    'happy': (0, 255, 0),      # Green
    'sad': (255, 0, 0),        # Blue
    'angry': (0, 0, 255),      # Red
    'surprise': (0, 255, 255), # Yellow
    'fear': (255, 0, 255),     # Magenta
    'disgust': (128, 0, 128),  # Purple
    'neutral': (255, 255, 255) # White
}

# ===== WEB API SETTINGS =====
API_HOST = '0.0.0.0'
API_PORT = 5000
DEBUG_MODE = True

# ===== LOGGING SETTINGS =====
# Save emotion logs to file
SAVE_LOGS = True
LOG_FILE = 'emotion_logs.csv'

# Log interval in seconds
LOG_INTERVAL = 1

# ===== PERFORMANCE SETTINGS =====
# Skip frames for better performance (process every Nth frame)
FRAME_SKIP = 1

# Resize frame before processing (smaller = faster)
PROCESS_SCALE = 1.0  # 1.0 = full resolution, 0.5 = half

# ===== OVERLAY SETTINGS =====
# Position of overlay window (x, y)
OVERLAY_POSITION = (10, 10)

# Overlay transparency (0.0 to 1.0)
OVERLAY_ALPHA = 0.8

# Overlay size
OVERLAY_WIDTH = 300
OVERLAY_HEIGHT = 150

# ===== ADVANCED SETTINGS =====
# DeepFace backend options: 'opencv', 'ssd', 'dlib', 'mtcnn', 'retinaface'
DEEPFACE_DETECTOR = 'opencv'

# DeepFace emotion actions
DEEPFACE_ACTIONS = ['emotion']

# Buffer size for emotion smoothing (average over N frames)
EMOTION_BUFFER_SIZE = 5

# Enable emotion history tracking
TRACK_HISTORY = True
HISTORY_MAX_SIZE = 1000
