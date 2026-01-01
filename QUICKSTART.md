# Emotion Detection System - Quick Start

## Installation (Windows)

1. **Run installer:**
   ```cmd
   install.bat
   ```

2. **Install OBS Virtual Camera:**
   - Download: https://obsproject.com/download
   - Install with Virtual Camera support

## Quick Start

### Option 1: Use the Quick Start Menu
```cmd
run.bat
```
Then select your mode!

### Option 2: Run Directly

**Basic Webcam Detection:**
```cmd
python src\basic_detection.py
```

**Virtual Camera (for Zoom/Teams):**
```cmd
python src\virtual_camera_mode.py
```

**Web Interface:**
```cmd
python src\app.py
```
Then open: http://localhost:5000

## Using with Video Calls

1. Run: `python src\virtual_camera_mode.py`
2. Open Zoom/Teams/Meet
3. Select "pyvirtualcam" as camera
4. Done! Emotions will appear on your video 🎉

## Problems?

**Camera not working?**
- Check config.py → CAMERA_INDEX (try 0, 1, 2)

**Virtual camera not in Zoom?**
- Restart Zoom
- Install OBS Virtual Camera

**Slow performance?**
- Edit config.py → FRAME_SKIP = 2
- Edit config.py → USE_MTCNN = False

## More Help

See USER_GUIDE.md for complete documentation!
