"""
Virtual Camera Mode - Integrate with Zoom, Teams, Google Meet
This is the Step 2 implementation with virtual camera support
"""

import cv2
from fer import FER
import sys
import os
import time

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    import pyvirtualcam
    PYVIRTUALCAM_AVAILABLE = True
except ImportError:
    PYVIRTUALCAM_AVAILABLE = False
    print("❌ pyvirtualcam not installed!")
    print("Install with: pip install pyvirtualcam")
    sys.exit(1)


def main():
    """
    Virtual camera mode for video conferencing
    Creates a virtual webcam that can be selected in Zoom/Teams/Meet
    """
    print("=" * 60)
    print("VIRTUAL CAMERA MODE - Emotion Detection for Video Calls")
    print("=" * 60)
    print("\n🎥 Starting virtual camera with emotion detection...")
    print("This will create a virtual camera that you can use in:")
    print("  • Zoom")
    print("  • Microsoft Teams")
    print("  • Google Meet")
    print("  • Any video conferencing app\n")
    
    # Initialize the webcam
    print("📹 Opening physical webcam...")
    cam = cv2.VideoCapture(config.CAMERA_INDEX)
    
    # Set camera properties
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cam.set(cv2.CAP_PROP_FPS, config.FPS)
    
    if not cam.isOpened():
        print("❌ Error: Could not open webcam")
        return
    
    print("✓ Physical webcam opened successfully!")
    
    # Get actual frame dimensions
    ret, test_frame = cam.read()
    if not ret:
        print("❌ Error: Could not read from webcam")
        cam.release()
        return
    
    height, width = test_frame.shape[:2]
    print(f"✓ Frame size: {width}x{height}")
    
    # Initialize the FER detector
    print(f"🧠 Initializing emotion detector (MTCNN: {config.USE_MTCNN})...")
    emotion_detector = FER(mtcnn=config.USE_MTCNN)
    print("✓ Emotion detector ready!")
    
    # Start the virtual camera
    print(f"\n🎬 Starting virtual camera at {config.VIRTUAL_CAMERA_FPS} FPS...")
    
    try:
        with pyvirtualcam.Camera(
            width=width,
            height=height,
            fps=config.VIRTUAL_CAMERA_FPS,
            fmt=pyvirtualcam.PixelFormat.BGR
        ) as virtual_cam:
            
            print("=" * 60)
            print(f"✅ Virtual camera '{virtual_cam.device}' is now ACTIVE!")
            print("=" * 60)
            print("\n📱 HOW TO USE:")
            print("1. Open your video conferencing app (Zoom, Teams, Meet)")
            print("2. Go to video settings")
            print("3. Select camera:", virtual_cam.device)
            print("4. Your video will now show emotion labels!")
            print("\n⌨️  Press Ctrl+C to stop\n")
            
            frame_count = 0
            start_time = time.time()
            
            while True:
                # Read a frame from the physical webcam
                success, frame = cam.read()
                if not success:
                    print("❌ Failed to read frame from webcam")
                    break
                
                frame_count += 1
                
                # Process for emotion detection (every Nth frame for performance)
                if frame_count % config.FRAME_SKIP == 0:
                    # Resize for processing if needed
                    if config.PROCESS_SCALE != 1.0:
                        process_width = int(width * config.PROCESS_SCALE)
                        process_height = int(height * config.PROCESS_SCALE)
                        process_frame = cv2.resize(frame, (process_width, process_height))
                    else:
                        process_frame = frame
                    
                    # Detect emotions
                    try:
                        result = emotion_detector.detect_emotions(process_frame)
                    except Exception as e:
                        print(f"⚠️  Detection error: {e}")
                        result = []
                    
                    # Draw results on the frame
                    for face in result:
                        (x, y, w, h) = face['box']
                        
                        # Scale coordinates back if needed
                        if config.PROCESS_SCALE != 1.0:
                            x = int(x / config.PROCESS_SCALE)
                            y = int(y / config.PROCESS_SCALE)
                            w = int(w / config.PROCESS_SCALE)
                            h = int(h / config.PROCESS_SCALE)
                        
                        emotions = face['emotions']
                        dominant_emotion = max(emotions, key=emotions.get)
                        score = emotions[dominant_emotion]
                        
                        # Skip low confidence detections
                        if score < config.CONFIDENCE_THRESHOLD:
                            continue
                        
                        # Get color
                        color = config.EMOTION_COLORS.get(
                            dominant_emotion.lower(),
                            config.BOX_COLOR
                        )
                        
                        # Draw bounding box
                        if config.SHOW_BOUNDING_BOX:
                            cv2.rectangle(frame, (x, y), (x+w, y+h), color, config.BOX_THICKNESS)
                        
                        # Prepare text
                        if config.SHOW_CONFIDENCE:
                            text = f"{dominant_emotion}: {score:.2f}"
                        else:
                            text = dominant_emotion
                        
                        # Add emoji
                        emoji_map = {
                            'happy': '😊', 'sad': '😢', 'angry': '😠',
                            'surprise': '😲', 'fear': '😨', 'disgust': '🤢',
                            'neutral': '😐'
                        }
                        emoji = emoji_map.get(dominant_emotion.lower(), '')
                        text = f"{emoji} {text}"
                        
                        # Text background
                        (text_width, text_height), _ = cv2.getTextSize(
                            text, cv2.FONT_HERSHEY_SIMPLEX,
                            config.FONT_SCALE, config.FONT_THICKNESS
                        )
                        cv2.rectangle(
                            frame, (x, y - text_height - 10),
                            (x + text_width, y), color, -1
                        )
                        
                        # Draw text
                        cv2.putText(
                            frame, text, (x, y - 5),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            config.FONT_SCALE, (0, 0, 0),
                            config.FONT_THICKNESS
                        )
                
                # Add watermark/status
                status_text = f"EmotionCam | FPS: {frame_count / (time.time() - start_time):.1f}"
                cv2.putText(
                    frame, status_text, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (255, 255, 255), 2
                )
                
                # Send the frame to the virtual camera
                virtual_cam.send(frame)
                
                # Sleep to maintain target FPS
                virtual_cam.sleep_until_next_frame()
                
                # Show preview window (optional)
                cv2.imshow('Virtual Camera Preview (Press Q to quit)', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n🛑 Stopping virtual camera...")
                    break
    
    except KeyboardInterrupt:
        print("\n\n🛑 Stopped by user (Ctrl+C)")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("🧹 Cleaning up...")
        cam.release()
        cv2.destroyAllWindows()
        print("✅ Virtual camera stopped successfully!")


if __name__ == "__main__":
    if not PYVIRTUALCAM_AVAILABLE:
        print("\n" + "="*60)
        print("INSTALLATION REQUIRED")
        print("="*60)
        print("\nTo use virtual camera mode, you need to install:")
        print("\n1. Python package:")
        print("   pip install pyvirtualcam")
        print("\n2. Virtual camera driver:")
        print("\n   Windows:")
        print("   - Download OBS Studio: https://obsproject.com/download")
        print("   - Or install OBS Virtual Camera")
        print("\n   macOS:")
        print("   - Install OBS Studio with virtual camera support")
        print("\n   Linux:")
        print("   - sudo apt-get install v4l2loopback-dkms")
        print("   - sudo modprobe v4l2loopback")
        print("\n" + "="*60)
    else:
        main()
