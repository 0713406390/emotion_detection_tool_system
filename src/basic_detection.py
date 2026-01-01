"""
Basic Emotion Detection - Simple webcam emotion detection
This is the Step 1 prototype as described in your requirements
"""

import cv2
from fer import FER
import sys
import os

# Add parent directory to path for config import
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


def main():
    """
    Basic emotion detection from webcam
    Displays emotion labels directly on the video feed
    """
    print("=" * 60)
    print("BASIC EMOTION DETECTION")
    print("=" * 60)
    print("\nStarting webcam emotion detection...")
    print("Press 'q' to quit\n")
    
    # Initialize the webcam
    cam = cv2.VideoCapture(config.CAMERA_INDEX)
    
    # Set camera properties
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cam.set(cv2.CAP_PROP_FPS, config.FPS)
    
    if not cam.isOpened():
        print("❌ Error: Could not open webcam")
        print("Please check:")
        print("  1. Webcam is connected")
        print("  2. No other application is using the webcam")
        print("  3. Camera permissions are granted")
        return
    
    print("✓ Webcam opened successfully!")
    
    # Initialize the FER detector with MTCNN for better face detection
    print(f"✓ Initializing FER detector (MTCNN: {config.USE_MTCNN})...")
    emotion_detector = FER(mtcnn=config.USE_MTCNN)
    print("✓ Detector ready!\n")
    
    frame_count = 0
    
    while True:
        # Read a frame from the webcam
        success, frame = cam.read()
        if not success:
            print("❌ Failed to read frame from webcam")
            break
        
        frame_count += 1
        
        # Process only every Nth frame for better performance
        if frame_count % config.FRAME_SKIP != 0:
            cv2.imshow('Emotion Detection', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            continue
        
        # Resize frame if needed for better performance
        if config.PROCESS_SCALE != 1.0:
            width = int(frame.shape[1] * config.PROCESS_SCALE)
            height = int(frame.shape[0] * config.PROCESS_SCALE)
            process_frame = cv2.resize(frame, (width, height))
        else:
            process_frame = frame
        
        # Detect emotions in the frame
        try:
            result = emotion_detector.detect_emotions(process_frame)
        except Exception as e:
            print(f"Detection error: {e}")
            result = []
        
        # Loop through the detected faces
        for face in result:
            # Get the bounding box of the face
            (x, y, w, h) = face['box']
            
            # Scale coordinates back if frame was resized
            if config.PROCESS_SCALE != 1.0:
                x = int(x / config.PROCESS_SCALE)
                y = int(y / config.PROCESS_SCALE)
                w = int(w / config.PROCESS_SCALE)
                h = int(h / config.PROCESS_SCALE)
            
            # Get all emotions
            emotions = face['emotions']
            
            # Get the dominant emotion and its score
            dominant_emotion = max(emotions, key=emotions.get)
            score = emotions[dominant_emotion]
            
            # Only show if confidence is above threshold
            if score < config.CONFIDENCE_THRESHOLD:
                continue
            
            # Get color for this emotion
            color = config.EMOTION_COLORS.get(
                dominant_emotion.lower(),
                config.BOX_COLOR
            )
            
            # Draw a rectangle around the face
            if config.SHOW_BOUNDING_BOX:
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    color,
                    config.BOX_THICKNESS
                )
            
            # Prepare the emotion text
            if config.SHOW_CONFIDENCE:
                emotion_text = f"{dominant_emotion}: {score:.2f}"
            else:
                emotion_text = dominant_emotion
            
            # Add emoji
            emoji_map = {
                'happy': '😊',
                'sad': '😢',
                'angry': '😠',
                'surprise': '😲',
                'fear': '😨',
                'disgust': '🤢',
                'neutral': '😐'
            }
            emoji = emoji_map.get(dominant_emotion.lower(), '')
            emotion_text = f"{emoji} {emotion_text}"
            
            # Calculate text size for background
            (text_width, text_height), baseline = cv2.getTextSize(
                emotion_text,
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                config.FONT_THICKNESS
            )
            
            # Draw background rectangle for text
            cv2.rectangle(
                frame,
                (x, y - text_height - 10),
                (x + text_width, y),
                color,
                -1  # Filled rectangle
            )
            
            # Put the emotion text above the rectangle
            cv2.putText(
                frame,
                emotion_text,
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                (0, 0, 0),  # Black text on colored background
                config.FONT_THICKNESS
            )
            
            # Print to console
            print(f"🎭 Detected: {dominant_emotion.upper()} (confidence: {score:.2%})")
        
        # Add instructions overlay
        instructions = "Press 'Q' to quit"
        cv2.putText(
            frame,
            instructions,
            (10, frame.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )
        
        # Display the resulting frame
        cv2.imshow('Emotion Detection', frame)
        
        # Break the loop if 'q' is pressed
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Release the webcam and destroy all windows
    print("\n✓ Cleaning up...")
    cam.release()
    cv2.destroyAllWindows()
    print("✓ Done!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
