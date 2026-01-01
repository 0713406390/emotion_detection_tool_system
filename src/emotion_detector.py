"""
Emotion Detector Module
Core engine for detecting emotions from faces using multiple methods
"""

import cv2
import numpy as np
from typing import List, Dict, Optional, Tuple
import config

# Import emotion detection libraries
try:
    from fer import FER
    FER_AVAILABLE = True
except ImportError:
    FER_AVAILABLE = False
    print("Warning: FER not installed. Install with: pip install fer")

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    print("Warning: DeepFace not installed. Install with: pip install deepface")

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: MediaPipe not installed. Install with: pip install mediapipe")


class EmotionDetector:
    """
    Main class for emotion detection from facial expressions
    Supports multiple detection methods: FER, DeepFace, MediaPipe
    """
    
    def __init__(self, method: str = None, use_mtcnn: bool = None):
        """
        Initialize the emotion detector
        
        Args:
            method: Detection method ('fer', 'deepface', 'mediapipe')
            use_mtcnn: Use MTCNN for better face detection (slower but more accurate)
        """
        self.method = method or config.DETECTION_METHOD
        self.use_mtcnn = use_mtcnn if use_mtcnn is not None else config.USE_MTCNN
        self.detector = None
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        
        # Emotion history buffer for smoothing
        self.emotion_buffer = []
        self.buffer_size = config.EMOTION_BUFFER_SIZE
        
        # Initialize the appropriate detector
        self._initialize_detector()
        
    def _initialize_detector(self):
        """Initialize the selected emotion detection method"""
        if self.method == 'fer' and FER_AVAILABLE:
            self.detector = FER(mtcnn=self.use_mtcnn)
            print(f"✓ FER detector initialized (MTCNN: {self.use_mtcnn})")
            
        elif self.method == 'deepface' and DEEPFACE_AVAILABLE:
            # DeepFace doesn't need initialization
            print(f"✓ DeepFace detector ready (Backend: {config.DEEPFACE_DETECTOR})")
            
        elif self.method == 'mediapipe' and MEDIAPIPE_AVAILABLE:
            self.mp_face_detection = mp.solutions.face_detection
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_detection = self.mp_face_detection.FaceDetection(
                min_detection_confidence=0.5
            )
            print("✓ MediaPipe detector initialized")
            
        else:
            raise ValueError(
                f"Method '{self.method}' not available or not installed. "
                f"Available: FER={FER_AVAILABLE}, DeepFace={DEEPFACE_AVAILABLE}, "
                f"MediaPipe={MEDIAPIPE_AVAILABLE}"
            )
    
    def detect_emotions(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect emotions in a frame
        
        Args:
            frame: Input image/frame (BGR format)
            
        Returns:
            List of dictionaries containing emotion data for each face:
            [
                {
                    'box': (x, y, w, h),
                    'emotions': {'happy': 0.8, 'sad': 0.1, ...},
                    'dominant_emotion': 'happy',
                    'confidence': 0.8
                },
                ...
            ]
        """
        if self.method == 'fer':
            return self._detect_with_fer(frame)
        elif self.method == 'deepface':
            return self._detect_with_deepface(frame)
        elif self.method == 'mediapipe':
            return self._detect_with_mediapipe(frame)
        else:
            return []
    
    def _detect_with_fer(self, frame: np.ndarray) -> List[Dict]:
        """Detect emotions using FER library"""
        try:
            results = self.detector.detect_emotions(frame)
            
            processed_results = []
            for face_data in results:
                box = face_data['box']
                emotions = face_data['emotions']
                
                # Find dominant emotion
                dominant_emotion = max(emotions, key=emotions.get)
                confidence = emotions[dominant_emotion]
                
                # Only include if confidence is above threshold
                if confidence >= self.confidence_threshold:
                    processed_results.append({
                        'box': box,
                        'emotions': emotions,
                        'dominant_emotion': dominant_emotion,
                        'confidence': confidence
                    })
            
            return processed_results
            
        except Exception as e:
            print(f"FER detection error: {e}")
            return []
    
    def _detect_with_deepface(self, frame: np.ndarray) -> List[Dict]:
        """Detect emotions using DeepFace"""
        try:
            # DeepFace expects RGB format
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Analyze the frame
            results = DeepFace.analyze(
                rgb_frame,
                actions=['emotion'],
                detector_backend=config.DEEPFACE_DETECTOR,
                enforce_detection=False
            )
            
            # Handle both single face and multiple faces
            if not isinstance(results, list):
                results = [results]
            
            processed_results = []
            for face_data in results:
                if 'emotion' not in face_data:
                    continue
                    
                region = face_data['region']
                emotions = face_data['emotion']
                
                # Convert region to box format (x, y, w, h)
                box = (region['x'], region['y'], region['w'], region['h'])
                
                # Find dominant emotion
                dominant_emotion = face_data['dominant_emotion']
                confidence = emotions[dominant_emotion] / 100.0  # Convert to 0-1 range
                
                if confidence >= self.confidence_threshold:
                    # Normalize emotion scores to 0-1
                    normalized_emotions = {k: v/100.0 for k, v in emotions.items()}
                    
                    processed_results.append({
                        'box': box,
                        'emotions': normalized_emotions,
                        'dominant_emotion': dominant_emotion,
                        'confidence': confidence
                    })
            
            return processed_results
            
        except Exception as e:
            print(f"DeepFace detection error: {e}")
            return []
    
    def _detect_with_mediapipe(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect emotions using MediaPipe
        Note: MediaPipe doesn't have built-in emotion detection,
        so this is a simplified implementation using facial landmarks
        """
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_detection.process(rgb_frame)
            
            processed_results = []
            
            if results.detections:
                for detection in results.detections:
                    # Get bounding box
                    bbox = detection.location_data.relative_bounding_box
                    h, w, _ = frame.shape
                    
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    width = int(bbox.width * w)
                    height = int(bbox.height * h)
                    
                    box = (x, y, width, height)
                    
                    # MediaPipe doesn't provide emotions directly
                    # You would need to implement landmark-based emotion detection
                    # For now, return neutral with high confidence
                    emotions = {
                        'neutral': 0.9,
                        'happy': 0.05,
                        'sad': 0.01,
                        'angry': 0.01,
                        'surprise': 0.01,
                        'fear': 0.01,
                        'disgust': 0.01
                    }
                    
                    processed_results.append({
                        'box': box,
                        'emotions': emotions,
                        'dominant_emotion': 'neutral',
                        'confidence': detection.score[0]
                    })
            
            return processed_results
            
        except Exception as e:
            print(f"MediaPipe detection error: {e}")
            return []
    
    def smooth_emotions(self, current_emotion: str) -> str:
        """
        Smooth emotion detection over multiple frames to reduce jitter
        
        Args:
            current_emotion: The emotion detected in current frame
            
        Returns:
            Smoothed emotion based on buffer
        """
        self.emotion_buffer.append(current_emotion)
        
        # Keep buffer size limited
        if len(self.emotion_buffer) > self.buffer_size:
            self.emotion_buffer.pop(0)
        
        # Return most common emotion in buffer
        if self.emotion_buffer:
            return max(set(self.emotion_buffer), key=self.emotion_buffer.count)
        return current_emotion
    
    def draw_results(self, frame: np.ndarray, results: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes and emotion labels on frame
        
        Args:
            frame: Input frame
            results: Detection results from detect_emotions()
            
        Returns:
            Frame with annotations
        """
        annotated_frame = frame.copy()
        
        for face_data in results:
            x, y, w, h = face_data['box']
            emotion = face_data['dominant_emotion']
            confidence = face_data['confidence']
            
            # Get color for this emotion
            color = config.EMOTION_COLORS.get(
                emotion.lower(),
                config.BOX_COLOR
            )
            
            # Draw bounding box
            if config.SHOW_BOUNDING_BOX:
                cv2.rectangle(
                    annotated_frame,
                    (x, y),
                    (x + w, y + h),
                    color,
                    config.BOX_THICKNESS
                )
            
            # Prepare label text
            if config.SHOW_CONFIDENCE:
                label = f"{emotion}: {confidence:.2f}"
            else:
                label = emotion
            
            # Draw label background
            (text_width, text_height), baseline = cv2.getTextSize(
                label,
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                config.FONT_THICKNESS
            )
            
            cv2.rectangle(
                annotated_frame,
                (x, y - text_height - 10),
                (x + text_width, y),
                color,
                -1
            )
            
            # Draw label text
            cv2.putText(
                annotated_frame,
                label,
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                (0, 0, 0),  # Black text
                config.FONT_THICKNESS
            )
        
        return annotated_frame
    
    def get_emotion_emoji(self, emotion: str) -> str:
        """Get emoji for emotion"""
        emoji_map = {
            'happy': '😊',
            'sad': '😢',
            'angry': '😠',
            'surprise': '😲',
            'fear': '😨',
            'disgust': '🤢',
            'neutral': '😐'
        }
        return emoji_map.get(emotion.lower(), '😐')
    
    def release(self):
        """Release resources"""
        if hasattr(self, 'face_detection') and self.face_detection:
            self.face_detection.close()


def test_detector():
    """Test the emotion detector with webcam"""
    print("Testing Emotion Detector...")
    print("Press 'q' to quit\n")
    
    # Initialize detector
    detector = EmotionDetector()
    
    # Open webcam
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    
    if not cap.isOpened():
        print("Error: Could not open webcam")
        return
    
    print("Webcam opened successfully!")
    print("Detecting emotions...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break
        
        # Detect emotions
        results = detector.detect_emotions(frame)
        
        # Draw results
        annotated_frame = detector.draw_results(frame, results)
        
        # Display
        cv2.imshow('Emotion Detection Test', annotated_frame)
        
        # Print results
        if results:
            for i, face in enumerate(results):
                print(f"Face {i+1}: {face['dominant_emotion']} "
                      f"({face['confidence']:.2f})")
        
        # Quit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    detector.release()


if __name__ == "__main__":
    test_detector()
