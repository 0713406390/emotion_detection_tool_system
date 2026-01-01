# 🎭 Real-Time Emotion Detection System

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![DeepFace](https://img.shields.io/badge/deepface-latest-orange.svg)](https://github.com/serengil/deepface)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive, real-time emotion detection system with advanced pattern analysis, timeline tracking, and web-based interface. Perfect for research, mental health monitoring, user experience studies, and educational purposes.

![Emotion Detection Demo](docs/demo.png)

## ✨ Features

### 🎥 Core Capabilities
- **Real-time emotion detection** from webcam feed with live updates
- **Advanced pattern analysis** with mood swing detection and stress level monitoring
- **Emotion timeline** with interactive Chart.js visualization
- **Multiple detection backends**: DeepFace (OpenCV, SSD, Dlib, MTCNN, RetinaFace)
- **High accuracy** emotion classification with confidence scores

### 📊 Analytics & Insights
- **Mood Swings Detection**: Track emotional transitions (positive ↔ negative)
- **Stress Level Monitoring**: Calculate percentage of negative emotions
- **Emotional Stability Score**: Measure emotional consistency over time
- **Dominant Emotion Tracking**: Identify most frequent emotional state
- **Emotion Sequence**: View last 5 detected emotions in real-time
- **Historical Data**: Access emotion history with timestamps and confidence scores

### 🌐 Web Interface
- **Modern, responsive UI** with gradient designs
- **Real-time video feed** with emotion overlay
- **Interactive timeline controls** (1, 2, 5, 10, 15-minute views)
- **Color-coded metrics** for quick interpretation
- **Auto-refresh** every 2 seconds for live updates
- **Camera controls** with start/stop functionality

### 🔌 REST API
- `/api/emotions/current` - Get current detected emotion
- `/api/emotions/history` - Retrieve emotion history
- `/api/emotions/timeline` - Get timeline with pattern analysis
- `/api/emotions/stats` - Get statistical summaries
- `/api/detect` - Upload images for batch processing

## 🎭 Supported Emotions

| Emotion | Emoji | Detection |
|---------|-------|-----------|
| Happy | 😊 | ✅ High accuracy |
| Sad | 😢 | ✅ High accuracy |
| Angry | 😠 | ✅ High accuracy |
| Surprised | 😲 | ✅ High accuracy |
| Fear | 😨 | ✅ Medium accuracy |
| Disgust | 🤢 | ✅ Medium accuracy |
| Neutral | 😐 | ✅ High accuracy |

## 📋 Requirements

### System Requirements
- **OS**: Windows 10/11, macOS 10.14+, Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher (tested on 3.13)
- **Webcam**: Any USB or built-in camera
- **RAM**: Minimum 4GB (8GB recommended)
- **CPU**: Multi-core processor recommended

### Python Dependencies
See [requirements.txt](requirements.txt) for complete list. Key packages:
- Flask 1.1+
- DeepFace
- OpenCV (cv2)
- TensorFlow
- NumPy
- FER 22.5.1

## 🚀 Installation

### Method 1: Automated Installation (Recommended)

#### Windows
```bash
install.bat
```

#### Linux/macOS
```bash
chmod +x install.sh
./install.sh
```

### Method 2: Manual Installation

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/emotion_detection_tool_system.git
cd emotion_detection_tool_system
```

#### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Install FER (Specific Version)
```bash
pip uninstall fer -y
pip install fer==22.5.1
```

## ⚡ Quick Start

### Running the Application

#### Windows
```bash
run.bat
```

#### Linux/macOS
```bash
chmod +x run.sh
./run.sh
```

#### Manual Start
```bash
python src/app.py
```

### Using the Web Interface

1. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

2. **Start the camera**:
   - Click the "Start Camera" button
   - Allow camera access if prompted by your browser
   - The video feed will appear with real-time emotion detection

3. **View pattern analysis**:
   - Scroll down to the "📈 Emotion Over Time" section
   - Select time range (1, 2, 5, 10, or 15 minutes)
   - View mood swings, stress level, stability score
   - See emotion sequence and interactive timeline graph

4. **Check history**:
   - View recent emotions in the history panel
   - Each entry shows emotion, confidence, and timestamp

5. **Stop the camera**:
   - Click "Stop Camera" when done
   - Camera resources will be released automatically

## 📖 Usage Guide

### Web Interface Features

#### Real-Time Detection
- Live video feed with emotion overlay
- Confidence score displayed as percentage
- Auto-refresh every 2 seconds
- Color-coded emotion indicators

#### Timeline Analysis
Select your preferred time window:
- **1 minute**: Ultra-short term patterns
- **2 minutes**: Short term fluctuations  
- **5 minutes**: Medium term trends (default)
- **10 minutes**: Longer term patterns
- **15 minutes**: Extended observation period

#### Pattern Metrics Explained

**🔄 Mood Swings**
- Counts transitions between positive (happy, surprise) and negative (sad, angry, fear) emotions
- Higher number = more emotional volatility
- Color-coded: Green (stable), Orange (moderate), Red (high volatility)

**📊 Stress Level**
- Percentage of time spent in negative emotions
- Calculation: (negative_emotions / total_emotions) × 100%
- Color-coded: Green (<30%), Orange (30-60%), Red (>60%)

**🎯 Stability Score**
- Measures emotional consistency (0-100%)
- Formula: 100 - (unique_emotions × 15) - (mood_swings × 10)
- Higher score = more stable emotional state
- Color-coded: Green (>70%), Orange (40-70%), Red (<40%)

**👑 Dominant Emotion**
- Most frequently detected emotion in the time window
- Shows emoji and emotion name
- Useful for understanding overall mood

**📝 Emotion Sequence**
- Last 5 detected emotions in chronological order
- Quick view of recent emotional flow
- Format: "happy → neutral → happy → surprise → happy"

**💡 Insights**
- AI-generated analysis of emotional patterns
- Personalized recommendations based on metrics
- Examples:
  - "Stable emotional state with minimal mood swings"
  - "Moderate stress detected. Consider taking breaks"
  - "High emotional volatility observed"

### REST API Usage

#### Get Current Emotion
```bash
curl http://localhost:5000/api/emotions/current
```

Response:
```json
{
  "emotion": "happy",
  "confidence": 0.89,
  "timestamp": "2026-01-01T10:30:45.123456",
  "all_emotions": {
    "happy": 0.89,
    "neutral": 0.06,
    "sad": 0.03,
    "angry": 0.01,
    "surprise": 0.01,
    "fear": 0.0,
    "disgust": 0.0
  }
}
```

#### Get Timeline with Pattern Analysis
```bash
curl "http://localhost:5000/api/emotions/timeline?minutes=5"
```

Response:
```json
{
  "success": true,
  "timeline": [
    {
      "emotion": "happy",
      "confidence": 0.89,
      "timestamp": "2026-01-01T10:30:45.123456"
    }
  ],
  "patterns": {
    "mood_swings": 2,
    "stress_level": 15.5,
    "stability_score": 75.0,
    "dominant_emotion": "happy",
    "emotion_sequence": "happy → neutral → happy",
    "analysis": "Stable emotional state with minimal mood swings"
  },
  "time_window_minutes": 5
}
```

#### Get History
```bash
curl "http://localhost:5000/api/emotions/history?limit=50"
```

#### Upload Image for Detection
```bash
curl -X POST -F "image=@photo.jpg" http://localhost:5000/api/detect
```

## ⚙️ Configuration

Edit [config.py](config.py) to customize:

```python
# Detection method
DETECTION_METHOD = 'deepface'  # Options: 'fer', 'deepface', 'mediapipe'

# Camera settings
CAMERA_INDEX = 0  # 0 for default webcam, 1 for external
FPS = 30
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720

# Confidence threshold
CONFIDENCE_THRESHOLD = 0.5

# Display settings
SHOW_BOUNDING_BOX = True
SHOW_CONFIDENCE = True
BOX_COLOR = (0, 255, 0)  # BGR format
```

## 🐛 Troubleshooting

### Camera Not Working
**Problem**: Camera F10 light stays on or camera won't start
**Solution**: 
- System automatically releases camera on exit
- Press Ctrl+C to ensure proper cleanup
- Check if another app is using the camera
- Restart the application

### FER Import Error
**Problem**: `ImportError: cannot import name 'FER' from 'fer'`
**Solution**:
```bash
pip uninstall fer -y
pip install fer==22.5.1
```

### Pattern Analysis Not Showing
**Problem**: Timeline shows "--" for all metrics
**Solution**:
- Start the camera first to begin detecting emotions
- Wait a few seconds for data to accumulate
- Pattern analysis updates every 2 seconds automatically

### Port Already in Use
**Problem**: `Address already in use` error
**Solution**:
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/macOS
lsof -ti:5000 | xargs kill -9
```

### Low Detection Accuracy
**Problem**: Emotions not detected accurately
**Solution**:
- Ensure good lighting conditions
- Face the camera directly
- Remove obstructions (hands, masks, etc.)
- Adjust CONFIDENCE_THRESHOLD in config.py
- Try different DETECTION_METHOD

## 📁 Project Structure

```
emotion_detection_tool_system/
├── src/
│   ├── app.py                    # Main Flask application
│   ├── emotion_detector.py       # Core detection engine
│   ├── basic_detection.py        # Simple webcam demo
│   ├── virtual_camera_mode.py    # Virtual camera for video calls
│   ├── overlay_mode.py           # Desktop overlay
│   ├── examples.py               # Usage examples
│   └── utils.py                  # Helper functions
├── static/
│   ├── style.css                 # Web interface styling
│   └── script.js                 # Frontend JavaScript
├── templates/
│   └── index.html                # Main web page
├── config.py                     # Configuration settings
├── requirements.txt              # Python dependencies
├── install.bat / install.sh      # Installation scripts
├── run.bat / run.sh              # Launch scripts
├── README.md                     # This file
├── LICENSE                       # MIT License
├── DEPLOYMENT.md                 # Deployment guide
└── .gitignore                    # Git ignore rules
```

## 🚀 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions on deploying to:
- Heroku
- Azure Web Apps
- Google Cloud Run
- AWS EC2
- Docker

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes:

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [DeepFace](https://github.com/serengil/deepface) - Face recognition and facial attribute analysis
- [FER](https://github.com/justinshenk/fer) - Facial Expression Recognition
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Chart.js](https://www.chartjs.org/) - JavaScript charting library
- [OpenCV](https://opencv.org/) - Computer vision library

## 📧 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/emotion_detection_tool_system/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/emotion_detection_tool_system/discussions)
- **Email**: your.email@example.com

## 🌟 Star History

If you find this project useful, please consider giving it a ⭐!

---

**Made with ❤️ for emotion detection research and applications**

1. Run the virtual camera mode:
   ```bash
   python src/virtual_camera_mode.py
   ```

2. Open your video conferencing app (Zoom, Teams, Google Meet)

3. In video settings, select "EmotionDetectionCam" as your camera

4. Your video feed will now show emotion labels in real-time!

## Configuration

Edit `config.py` to customize:
- Emotion detection model (FER, DeepFace, MediaPipe)
- Frame rate and resolution
- Overlay style and colors
- Confidence threshold

## Project Structure

```
emotion_detection_tool_system/
├── src/
│   ├── basic_detection.py          # Simple webcam emotion detection
│   ├── virtual_camera_mode.py      # Virtual camera for video calls
│   ├── emotion_detector.py         # Core detection engine
│   ├── overlay_mode.py             # Desktop overlay
│   ├── app.py                      # Web interface and API
│   └── utils.py                    # Helper functions
├── models/                         # Pre-trained models
├── static/                         # Web interface assets
├── templates/                      # HTML templates
├── requirements.txt
├── config.py
└── README.md
```

## API Endpoints

- `POST /api/detect` - Upload image for emotion detection
- `GET /api/stream` - Get live webcam stream with emotions
- `GET /api/emotions` - Get emotion history/stats

## Troubleshooting

### Virtual Camera Not Showing Up
- Restart your video conferencing app
- Check if virtual camera driver is installed
- Try running with administrator privileges

### Low Performance
- Reduce resolution in config.py
- Switch to a faster detection model
- Close other applications

### No Face Detected
- Ensure good lighting
- Face the camera directly
- Adjust confidence threshold in config.py

## License

MIT License - feel free to use for personal or commercial projects!

## Contributing

Pull requests are welcome! For major changes, please open an issue first.
