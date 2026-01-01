"""
Examples of using the Emotion Detection System
"""

import cv2
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.emotion_detector import EmotionDetector
from src.utils import *
import config


def example_1_basic_detection():
    """Example 1: Basic emotion detection from webcam"""
    print("\n=== Example 1: Basic Detection ===\n")
    
    detector = EmotionDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print("Press 'q' to quit...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        results = detector.detect_emotions(frame)
        annotated = detector.draw_results(frame, results)
        
        cv2.imshow('Example 1: Basic Detection', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


def example_2_emotion_smoothing():
    """Example 2: Smoothed emotion detection"""
    print("\n=== Example 2: Smoothed Detection ===\n")
    
    detector = EmotionDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print("This example uses emotion smoothing to reduce jitter")
    print("Press 'q' to quit...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        results = detector.detect_emotions(frame)
        
        # Apply smoothing
        if results:
            for face in results:
                smoothed_emotion = detector.smooth_emotions(face['dominant_emotion'])
                face['dominant_emotion'] = smoothed_emotion
        
        annotated = detector.draw_results(frame, results)
        cv2.imshow('Example 2: Smoothed Detection', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


def example_3_emotion_chart():
    """Example 3: Emotion chart visualization"""
    print("\n=== Example 3: Emotion Chart ===\n")
    
    detector = EmotionDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print("Shows emotion distribution as a bar chart")
    print("Press 'q' to quit...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        results = detector.detect_emotions(frame)
        annotated = detector.draw_results(frame, results)
        
        # Create emotion chart
        if results:
            emotions = results[0]['emotions']
            chart = create_emotion_chart(emotions)
            
            # Show both video and chart
            combined = cv2.hconcat([annotated, chart])
            cv2.imshow('Example 3: With Chart', combined)
        else:
            cv2.imshow('Example 3: With Chart', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


def example_4_save_logs():
    """Example 4: Save emotion logs to file"""
    print("\n=== Example 4: Save Logs ===\n")
    
    detector = EmotionDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print("Saving emotion detections to emotion_logs.csv")
    print("Press 'q' to quit...")
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        results = detector.detect_emotions(frame)
        annotated = detector.draw_results(frame, results)
        
        # Save to log every second
        if frame_count % 30 == 0 and results:
            for face in results:
                save_emotion_log({
                    'emotion': face['dominant_emotion'],
                    'confidence': face['confidence'],
                    'emotions': face['emotions']
                })
                print(f"Logged: {face['dominant_emotion']} ({face['confidence']:.2f})")
        
        cv2.imshow('Example 4: Logging', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n✓ Logs saved to emotion_logs.csv")


def example_5_multiple_methods():
    """Example 5: Compare different detection methods"""
    print("\n=== Example 5: Compare Methods ===\n")
    
    methods = ['fer']  # Add 'deepface', 'mediapipe' if installed
    detectors = {method: EmotionDetector(method=method) for method in methods}
    
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    
    print(f"Comparing {len(methods)} detection method(s)")
    print("Press 'q' to quit...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frames = []
        
        for method, detector in detectors.items():
            frame_copy = frame.copy()
            results = detector.detect_emotions(frame_copy)
            annotated = detector.draw_results(frame_copy, results)
            
            # Add method label
            cv2.putText(
                annotated, method.upper(), (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
            )
            
            frames.append(annotated)
        
        # Show side by side if multiple methods
        if len(frames) > 1:
            combined = cv2.hconcat(frames)
            cv2.imshow('Example 5: Method Comparison', combined)
        else:
            cv2.imshow('Example 5: Method Comparison', frames[0])
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()


def example_6_image_file():
    """Example 6: Detect emotions in image file"""
    print("\n=== Example 6: Image File Detection ===\n")
    
    detector = EmotionDetector()
    
    # Create a sample by capturing from webcam
    print("Capturing a frame from webcam...")
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("Could not capture from webcam")
        return
    
    # Save the frame
    cv2.imwrite('temp_image.jpg', frame)
    print("✓ Image saved as temp_image.jpg")
    
    # Load and detect
    image = cv2.imread('temp_image.jpg')
    results = detector.detect_emotions(image)
    
    print(f"\nFound {len(results)} face(s)")
    
    for i, face in enumerate(results):
        print(f"\nFace {i+1}:")
        print(f"  Emotion: {face['dominant_emotion']}")
        print(f"  Confidence: {face['confidence']:.2%}")
        print(f"  All emotions: {face['emotions']}")
    
    # Show result
    annotated = detector.draw_results(image, results)
    cv2.imshow('Example 6: Image File', annotated)
    print("\nPress any key to close...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    
    # Cleanup
    os.remove('temp_image.jpg')


def example_7_fps_counter():
    """Example 7: Monitor FPS performance"""
    print("\n=== Example 7: FPS Monitoring ===\n")
    
    detector = EmotionDetector()
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    fps_counter = create_fps_counter()
    
    print("Monitoring frames per second")
    print("Press 'q' to quit...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        fps_counter.update()
        
        results = detector.detect_emotions(frame)
        annotated = detector.draw_results(frame, results)
        
        # Show FPS
        fps_text = f"FPS: {fps_counter.get_fps():.1f}"
        cv2.putText(
            annotated, fps_text, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
        )
        
        cv2.imshow('Example 7: FPS Monitor', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n✓ Average FPS: {fps_counter.get_fps():.1f}")


def main():
    """Run example selector"""
    print("=" * 60)
    print("EMOTION DETECTION EXAMPLES")
    print("=" * 60)
    
    examples = [
        ("Basic Detection", example_1_basic_detection),
        ("Smoothed Detection", example_2_emotion_smoothing),
        ("With Emotion Chart", example_3_emotion_chart),
        ("Save Logs", example_4_save_logs),
        ("Compare Methods", example_5_multiple_methods),
        ("Image File Detection", example_6_image_file),
        ("FPS Monitoring", example_7_fps_counter),
    ]
    
    print("\nSelect an example to run:\n")
    for i, (name, _) in enumerate(examples, 1):
        print(f"{i}. {name}")
    
    print("\n0. Run all examples")
    
    choice = input("\nEnter your choice (0-7): ").strip()
    
    try:
        choice = int(choice)
        
        if choice == 0:
            for name, func in examples:
                print(f"\n{'='*60}")
                print(f"Running: {name}")
                print('='*60)
                func()
                input("\nPress Enter to continue to next example...")
        elif 1 <= choice <= len(examples):
            examples[choice - 1][1]()
        else:
            print("Invalid choice!")
    except ValueError:
        print("Please enter a number!")
    except KeyboardInterrupt:
        print("\n\nExamples stopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
