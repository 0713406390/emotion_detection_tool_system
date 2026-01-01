# Emotion Detection System - User Guide

## Table of Contents
1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Usage Modes](#usage-modes)
4. [Video Call Integration](#video-call-integration)
5. [Configuration](#configuration)
6. [Troubleshooting](#troubleshooting)
7. [API Reference](#api-reference)

## Introduction

This emotion detection system analyzes facial expressions in real-time to identify emotions. It supports multiple modes of operation and can integrate with video conferencing platforms like Zoom, Teams, and Google Meet.

### Supported Emotions
- **Happy** 😊 - Smiling, positive expression
- **Sad** 😢 - Frowning, downcast expression
- **Angry** 😠 - Tense, furrowed brows
- **Surprised** 😲 - Wide eyes, open mouth
- **Fear** 😨 - Wide eyes, tense expression
- **Disgust** 🤢 - Wrinkled nose, squinted eyes
- **Neutral** 😐 - Relaxed, no strong emotion

## Installation

### Windows Installation

1. **Install Python 3.7+**
   - Download from [python.org](https://www.python.org/)
   - Make sure to check "Add Python to PATH" during installation

2. **Run the installation script:**
   ```cmd
   install.bat
   ```

3. **Install Virtual Camera Driver (for video calls):**
   - Download OBS Studio: https://obsproject.com/download
   - Install with Virtual Camera support

### Linux/Mac Installation

1. **Install Python 3.7+**
   ```bash
   sudo apt-get install python3 python3-pip  # Ubuntu/Debian
   brew install python3  # macOS
   ```

2. **Run the installation script:**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

3. **Install Virtual Camera Driver:**
   
   **Linux:**
   ```bash
   sudo apt-get install v4l2loopback-dkms
   sudo modprobe v4l2loopback devices=1 video_nr=2 card_label="EmotionCam"
   ```
   
   **macOS:**
   - Install OBS Studio with virtual camera support

## Usage Modes

### 1. Basic Webcam Detection

The simplest way to test emotion detection:

```bash
python src/basic_detection.py
```

**Features:**
- Real-time emotion detection from webcam
- Displays emotion labels on video feed
- Shows confidence scores
- Press 'Q' to quit

**Use Case:** Testing, local monitoring, demonstrations

### 2. Virtual Camera Mode (for Video Calls)

Creates a virtual webcam with emotion overlays:

```bash
python src/virtual_camera_mode.py
```

**Features:**
- Creates a virtual camera device
- Works with Zoom, Teams, Google Meet, etc.
- Real-time emotion overlays on your video
- Professional-looking interface

**Use Case:** Video conferencing with emotion feedback

### 3. Web Interface

Full-featured web dashboard:

```bash
python src/app.py
```

Then open: http://localhost:5000

**Features:**
- Live video feed with emotions
- Upload images for analysis
- Emotion statistics and history
- REST API for integration
- Beautiful web interface

**Use Case:** Monitoring, analysis, integration with other systems

### 4. Desktop Overlay

Non-intrusive floating window:

```bash
python src/overlay_mode.py
```

**Features:**
- Always-on-top window
- Minimal, transparent overlay
- Continuous emotion monitoring
- Moveable and resizable

**Use Case:** Background monitoring during work/gaming

## Video Call Integration

### Step-by-Step: Using with Zoom

1. **Start Virtual Camera:**
   ```bash
   python src/virtual_camera_mode.py
   ```

2. **Open Zoom**
   - Go to Settings → Video
   - Select camera: "pyvirtualcam" or "EmotionDetectionCam"

3. **Start/Join Meeting**
   - Your video will now show emotion labels!
   - Other participants will see the overlays too

### Step-by-Step: Using with Microsoft Teams

1. **Start Virtual Camera:**
   ```bash
   python src/virtual_camera_mode.py
   ```

2. **Open Teams**
   - Click your profile picture → Settings → Devices
   - Under Camera, select "pyvirtualcam"

3. **Join Meeting**
   - Your emotions will be displayed in real-time

### Step-by-Step: Using with Google Meet

1. **Start Virtual Camera:**
   ```bash
   python src/virtual_camera_mode.py
   ```

2. **Open Google Meet**
   - Before joining, click Settings (⚙️)
   - Video → Select "pyvirtualcam"

3. **Join Meeting**
   - Emotions will overlay on your video feed

## Configuration

Edit `config.py` to customize behavior:

### Detection Settings
```python
DETECTION_METHOD = 'fer'  # Options: 'fer', 'deepface', 'mediapipe'
USE_MTCNN = True  # Better accuracy, slower
CONFIDENCE_THRESHOLD = 0.5  # Min confidence (0.0-1.0)
```

### Camera Settings
```python
CAMERA_INDEX = 0  # 0 = default webcam, 1 = external
FPS = 30
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
```

### Display Settings
```python
SHOW_BOUNDING_BOX = True
SHOW_CONFIDENCE = True
BOX_COLOR = (0, 255, 0)  # Green (B, G, R)
FONT_SCALE = 0.9
```

### Performance Settings
```python
FRAME_SKIP = 1  # Process every Nth frame
PROCESS_SCALE = 1.0  # 0.5 = half resolution (faster)
```

## Troubleshooting

### Issue: "No module named 'fer'"
**Solution:**
```bash
pip install fer
```

### Issue: "Camera not found"
**Solution:**
1. Check if webcam is connected
2. Close other apps using webcam
3. Try different camera index in config.py:
   ```python
   CAMERA_INDEX = 1  # Try 0, 1, 2, etc.
   ```

### Issue: Virtual camera not showing in Zoom
**Solution:**
1. Restart Zoom completely
2. Check if virtual camera driver is installed
3. Run with administrator privileges (Windows)
4. Check if pyvirtualcam is installed:
   ```bash
   pip install pyvirtualcam
   ```

### Issue: Low FPS / Laggy performance
**Solution:**
1. Reduce resolution in config.py:
   ```python
   FRAME_WIDTH = 640
   FRAME_HEIGHT = 480
   ```

2. Enable frame skipping:
   ```python
   FRAME_SKIP = 2  # Process every 2nd frame
   ```

3. Use faster detection:
   ```python
   USE_MTCNN = False
   ```

### Issue: No face detected
**Solution:**
1. Ensure good lighting
2. Face camera directly
3. Lower confidence threshold:
   ```python
   CONFIDENCE_THRESHOLD = 0.3
   ```

### Issue: Wrong emotion detected
**Solution:**
1. Ensure consistent lighting
2. Try different detection method:
   ```python
   DETECTION_METHOD = 'deepface'
   ```

3. Enable emotion smoothing (reduces jitter)

## API Reference

### REST API Endpoints

#### POST /api/detect
Upload image for emotion detection

**Request:**
```bash
curl -X POST -F "image=@photo.jpg" http://localhost:5000/api/detect
```

**Response:**
```json
{
  "success": true,
  "faces": [
    {
      "emotion": "happy",
      "confidence": 0.85,
      "emotions": {
        "happy": 0.85,
        "neutral": 0.10,
        "sad": 0.05
      },
      "box": [100, 120, 200, 250]
    }
  ],
  "timestamp": "2025-12-31T10:30:00"
}
```

#### GET /api/emotions/current
Get current emotion from webcam

**Response:**
```json
{
  "success": true,
  "faces": [
    {
      "emotion": "happy",
      "confidence": 0.82,
      "emotions": {...}
    }
  ]
}
```

#### GET /api/emotions/history?limit=50
Get emotion detection history

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "timestamp": "2025-12-31T10:30:00",
      "emotion": "happy",
      "confidence": 0.85,
      "all_emotions": {...}
    }
  ],
  "total": 150
}
```

#### GET /api/emotions/stats
Get emotion statistics

**Response:**
```json
{
  "success": true,
  "stats": {
    "total_detections": 1000,
    "emotion_counts": {
      "happy": 450,
      "neutral": 300,
      "sad": 150
    },
    "emotion_percentages": {
      "happy": 45.0,
      "neutral": 30.0,
      "sad": 15.0
    },
    "most_common_emotion": "happy",
    "average_confidence": 0.78
  }
}
```

#### GET /api/config
Get current configuration

#### GET /health
Health check endpoint

## Advanced Usage

### Using with Python Code

```python
from src.emotion_detector import EmotionDetector
import cv2

# Initialize detector
detector = EmotionDetector(method='fer', use_mtcnn=True)

# Capture from webcam
cap = cv2.VideoCapture(0)
ret, frame = cap.read()

# Detect emotions
results = detector.detect_emotions(frame)

for face in results:
    print(f"Emotion: {face['dominant_emotion']}")
    print(f"Confidence: {face['confidence']}")
    print(f"All emotions: {face['emotions']}")

# Draw results
annotated = detector.draw_results(frame, results)
cv2.imshow('Result', annotated)
```

### Docker Deployment

```bash
# Build image
docker build -t emotion-detection .

# Run container
docker run -p 5000:5000 --device=/dev/video0 emotion-detection

# Or use docker-compose
docker-compose up
```

### Batch Processing Images

```python
import glob
from src.emotion_detector import EmotionDetector
import cv2

detector = EmotionDetector()

for img_path in glob.glob('images/*.jpg'):
    image = cv2.imread(img_path)
    results = detector.detect_emotions(image)
    print(f"{img_path}: {results}")
```

## Tips for Best Results

1. **Lighting:** Ensure face is well-lit, avoid backlighting
2. **Position:** Face camera directly, avoid extreme angles
3. **Distance:** Stay within 1-3 feet from camera
4. **Expression:** Make clear, deliberate expressions for testing
5. **Stability:** Keep head relatively still for consistent detection

## Privacy & Ethics

- All processing is done locally (no cloud uploads)
- No data is stored unless you enable logging
- Use responsibly - inform participants if recording/detecting
- Respect privacy laws in your jurisdiction

## Support

For issues, questions, or contributions:
- Check troubleshooting section above
- Review config.py settings
- Test with basic_detection.py first
- Check logs for error messages

## License

MIT License - Free for personal and commercial use!
