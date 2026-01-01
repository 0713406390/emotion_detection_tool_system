"""
Desktop Overlay Mode - Non-intrusive emotion monitoring
Shows emotion detection in a separate always-on-top window
"""

import cv2
from fer import FER
import sys
import os
import tkinter as tk
from PIL import Image, ImageTk
import threading

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class EmotionOverlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Emotion Monitor")
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', config.OVERLAY_ALPHA)
        
        # Set window size and position
        self.root.geometry(
            f"{config.OVERLAY_WIDTH}x{config.OVERLAY_HEIGHT}"
            f"+{config.OVERLAY_POSITION[0]}+{config.OVERLAY_POSITION[1]}"
        )
        
        # Create UI elements
        self.setup_ui()
        
        # Initialize detector
        self.detector = FER(mtcnn=config.USE_MTCNN)
        self.camera = cv2.VideoCapture(config.CAMERA_INDEX)
        
        # Running flag
        self.running = True
        
        # Start detection thread
        self.detection_thread = threading.Thread(target=self.detect_loop)
        self.detection_thread.daemon = True
        self.detection_thread.start()
    
    def setup_ui(self):
        """Setup the UI elements"""
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="🎭 Emotion Monitor",
            font=('Arial', 12, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        title_label.pack(pady=(0, 10))
        
        # Emotion display
        self.emotion_label = tk.Label(
            main_frame,
            text="😐 Neutral",
            font=('Arial', 24, 'bold'),
            bg='#2c3e50',
            fg='white'
        )
        self.emotion_label.pack(pady=10)
        
        # Confidence display
        self.confidence_label = tk.Label(
            main_frame,
            text="Confidence: --",
            font=('Arial', 10),
            bg='#2c3e50',
            fg='#95a5a6'
        )
        self.confidence_label.pack()
        
        # Close button
        close_btn = tk.Button(
            main_frame,
            text="✕ Close",
            command=self.close,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10),
            relief=tk.FLAT
        )
        close_btn.pack(pady=(10, 0))
    
    def detect_loop(self):
        """Continuous detection loop"""
        while self.running:
            ret, frame = self.camera.read()
            if not ret:
                continue
            
            try:
                results = self.detector.detect_emotions(frame)
                
                if results:
                    face = results[0]
                    emotions = face['emotions']
                    dominant = max(emotions, key=emotions.get)
                    confidence = emotions[dominant]
                    
                    # Update UI
                    self.update_display(dominant, confidence)
            except Exception as e:
                print(f"Detection error: {e}")
            
            # Control frame rate
            cv2.waitKey(100)
    
    def update_display(self, emotion, confidence):
        """Update the overlay display"""
        emoji_map = {
            'happy': '😊', 'sad': '😢', 'angry': '😠',
            'surprise': '😲', 'fear': '😨', 'disgust': '🤢',
            'neutral': '😐'
        }
        
        emoji = emoji_map.get(emotion.lower(), '😐')
        emotion_text = f"{emoji} {emotion.capitalize()}"
        confidence_text = f"Confidence: {confidence:.1%}"
        
        self.emotion_label.config(text=emotion_text)
        self.confidence_label.config(text=confidence_text)
    
    def close(self):
        """Close the overlay"""
        self.running = False
        self.camera.release()
        self.root.destroy()
    
    def run(self):
        """Run the overlay"""
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.mainloop()


def main():
    print("=" * 60)
    print("DESKTOP OVERLAY MODE")
    print("=" * 60)
    print("\nStarting emotion detection overlay...")
    print("This window will stay on top of all other windows.")
    print("You can move it anywhere on your screen.")
    print("\n✓ Starting...\n")
    
    overlay = EmotionOverlay()
    overlay.run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Overlay closed")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
