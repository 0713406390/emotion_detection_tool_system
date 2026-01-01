"""
Utility functions for the emotion detection system
"""

import cv2
import numpy as np
from datetime import datetime
import json
import csv
import os
import config


def save_emotion_log(emotion_data, filename=None):
    """
    Save emotion detection data to CSV file
    
    Args:
        emotion_data: Dictionary with emotion information
        filename: Output CSV filename (default from config)
    """
    if not config.SAVE_LOGS:
        return
    
    filename = filename or config.LOG_FILE
    
    # Check if file exists
    file_exists = os.path.isfile(filename)
    
    # Write to CSV
    with open(filename, 'a', newline='') as f:
        fieldnames = ['timestamp', 'emotion', 'confidence', 'all_emotions']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        if not file_exists:
            writer.writeheader()
        
        writer.writerow({
            'timestamp': emotion_data.get('timestamp', datetime.now().isoformat()),
            'emotion': emotion_data.get('emotion', ''),
            'confidence': emotion_data.get('confidence', 0),
            'all_emotions': json.dumps(emotion_data.get('emotions', {}))
        })


def load_emotion_logs(filename=None):
    """
    Load emotion logs from CSV file
    
    Args:
        filename: CSV filename to load
        
    Returns:
        List of emotion data dictionaries
    """
    filename = filename or config.LOG_FILE
    
    if not os.path.exists(filename):
        return []
    
    logs = []
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['confidence'] = float(row['confidence'])
            row['all_emotions'] = json.loads(row['all_emotions'])
            logs.append(row)
    
    return logs


def calculate_emotion_statistics(emotion_logs):
    """
    Calculate statistics from emotion logs
    
    Args:
        emotion_logs: List of emotion data dictionaries
        
    Returns:
        Dictionary with statistics
    """
    if not emotion_logs:
        return {}
    
    # Count emotions
    emotion_counts = {}
    total_confidence = 0
    
    for log in emotion_logs:
        emotion = log['emotion']
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        total_confidence += log['confidence']
    
    # Calculate percentages
    total = len(emotion_logs)
    emotion_percentages = {
        emotion: (count / total) * 100
        for emotion, count in emotion_counts.items()
    }
    
    # Find most common
    most_common = max(emotion_counts, key=emotion_counts.get) if emotion_counts else None
    
    # Average confidence
    avg_confidence = total_confidence / total if total > 0 else 0
    
    return {
        'total_detections': total,
        'emotion_counts': emotion_counts,
        'emotion_percentages': emotion_percentages,
        'most_common_emotion': most_common,
        'average_confidence': avg_confidence
    }


def create_emotion_chart(emotion_data, width=400, height=300):
    """
    Create a simple bar chart visualization of emotions
    
    Args:
        emotion_data: Dictionary with emotion scores
        width: Chart width
        height: Chart height
        
    Returns:
        numpy array image of the chart
    """
    # Create blank image
    chart = np.ones((height, width, 3), dtype=np.uint8) * 255
    
    # Sort emotions by score
    emotions = sorted(emotion_data.items(), key=lambda x: x[1], reverse=True)
    
    if not emotions:
        return chart
    
    # Calculate bar dimensions
    bar_height = height // (len(emotions) + 1)
    max_score = max(score for _, score in emotions)
    
    # Draw bars
    y = bar_height // 2
    for emotion, score in emotions:
        # Calculate bar width
        bar_width = int((score / max_score) * (width - 150))
        
        # Get color
        color_bgr = config.EMOTION_COLORS.get(emotion.lower(), (128, 128, 128))
        
        # Draw bar
        cv2.rectangle(
            chart,
            (100, y),
            (100 + bar_width, y + bar_height - 10),
            color_bgr,
            -1
        )
        
        # Draw emotion label
        cv2.putText(
            chart,
            emotion,
            (10, y + bar_height // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 0),
            1
        )
        
        # Draw score
        cv2.putText(
            chart,
            f"{score:.2f}",
            (110 + bar_width, y + bar_height // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (0, 0, 0),
            1
        )
        
        y += bar_height
    
    return chart


def resize_with_aspect_ratio(image, width=None, height=None, inter=cv2.INTER_AREA):
    """
    Resize image while maintaining aspect ratio
    
    Args:
        image: Input image
        width: Target width
        height: Target height
        inter: Interpolation method
        
    Returns:
        Resized image
    """
    (h, w) = image.shape[:2]
    
    if width is None and height is None:
        return image
    
    if width is None:
        r = height / float(h)
        dim = (int(w * r), height)
    else:
        r = width / float(w)
        dim = (width, int(h * r))
    
    return cv2.resize(image, dim, interpolation=inter)


def add_watermark(frame, text="EmotionDetection", position="bottom-right", opacity=0.5):
    """
    Add watermark text to frame
    
    Args:
        frame: Input frame
        text: Watermark text
        position: Position (top-left, top-right, bottom-left, bottom-right)
        opacity: Watermark opacity (0-1)
        
    Returns:
        Frame with watermark
    """
    h, w = frame.shape[:2]
    
    # Get text size
    (text_width, text_height), baseline = cv2.getTextSize(
        text,
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        2
    )
    
    # Calculate position
    padding = 10
    if position == "top-left":
        x, y = padding, text_height + padding
    elif position == "top-right":
        x, y = w - text_width - padding, text_height + padding
    elif position == "bottom-left":
        x, y = padding, h - padding
    else:  # bottom-right
        x, y = w - text_width - padding, h - padding
    
    # Create overlay
    overlay = frame.copy()
    cv2.putText(
        overlay,
        text,
        (x, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )
    
    # Blend
    cv2.addWeighted(overlay, opacity, frame, 1 - opacity, 0, frame)
    
    return frame


def check_camera_available(camera_index=0):
    """
    Check if camera is available
    
    Args:
        camera_index: Camera index to check
        
    Returns:
        Boolean indicating if camera is available
    """
    cap = cv2.VideoCapture(camera_index)
    available = cap.isOpened()
    cap.release()
    return available


def list_available_cameras(max_test=10):
    """
    List all available cameras
    
    Args:
        max_test: Maximum number of camera indices to test
        
    Returns:
        List of available camera indices
    """
    available = []
    for i in range(max_test):
        if check_camera_available(i):
            available.append(i)
    return available


def format_emotion_text(emotion, confidence, include_emoji=True):
    """
    Format emotion text with emoji and confidence
    
    Args:
        emotion: Emotion name
        confidence: Confidence score (0-1)
        include_emoji: Whether to include emoji
        
    Returns:
        Formatted string
    """
    emoji_map = {
        'happy': '😊',
        'sad': '😢',
        'angry': '😠',
        'surprise': '😲',
        'fear': '😨',
        'disgust': '🤢',
        'neutral': '😐'
    }
    
    emoji = emoji_map.get(emotion.lower(), '😐') if include_emoji else ''
    
    if config.SHOW_CONFIDENCE:
        return f"{emoji} {emotion}: {confidence:.2%}".strip()
    else:
        return f"{emoji} {emotion}".strip()


def create_fps_counter():
    """
    Create an FPS counter
    
    Returns:
        FPS counter object with update() and get_fps() methods
    """
    class FPSCounter:
        def __init__(self):
            self.start_time = datetime.now()
            self.frame_count = 0
            self.fps = 0
        
        def update(self):
            self.frame_count += 1
            elapsed = (datetime.now() - self.start_time).total_seconds()
            if elapsed > 1.0:
                self.fps = self.frame_count / elapsed
                self.frame_count = 0
                self.start_time = datetime.now()
        
        def get_fps(self):
            return self.fps
    
    return FPSCounter()


if __name__ == "__main__":
    # Test utilities
    print("Testing utilities...")
    
    # Check cameras
    print("\nAvailable cameras:")
    cameras = list_available_cameras()
    for cam_id in cameras:
        print(f"  Camera {cam_id}")
    
    # Test emotion formatting
    print("\nEmotion formatting:")
    print(format_emotion_text("happy", 0.85))
    print(format_emotion_text("sad", 0.72, include_emoji=False))
    
    print("\n✓ Utilities test complete!")
