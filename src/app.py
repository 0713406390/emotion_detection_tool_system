"""
Web Application and REST API for Emotion Detection
Provides web interface and API endpoints for the emotion detection system
"""

from flask import Flask, render_template, Response, jsonify, request
from flask_cors import CORS
import cv2
import sys
import os
import base64
import numpy as np
from datetime import datetime, timedelta
import json
import atexit
import signal
from collections import deque

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

# Try to import production config if available
try:
    from production_config import get_config
    USE_PRODUCTION_CONFIG = True
except ImportError:
    USE_PRODUCTION_CONFIG = False

from src.emotion_detector import EmotionDetector

# Initialize Flask app
app = Flask(__name__,
            template_folder='../templates',
            static_folder='../static')

# Apply production config if available and FLASK_ENV is production
if USE_PRODUCTION_CONFIG and os.environ.get('FLASK_ENV') == 'production':
    config_class = get_config()
    app.config.from_object(config_class)
    if hasattr(config_class, 'init_app'):
        config_class.init_app(app)
    print("✓ Production configuration loaded")
else:
    # Development mode - allow all CORS
    print("✓ Development configuration loaded")
    # Set a basic secret key for development (still better than none)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

CORS(app)


# Security headers for production
@app.after_request
def set_security_headers(response):
    """Add security headers to all responses"""
    if os.environ.get('FLASK_ENV') == 'production':
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:;"
    return response

# Initialize emotion detector
detector = EmotionDetector()

# Global variables
camera = None
emotion_history = []


def cleanup_camera():
    """Clean up camera resources"""
    global camera
    if camera is not None:
        try:
            camera.release()
            print("✓ Camera released")
        except:
            pass
        camera = None
    cv2.destroyAllWindows()


# Register cleanup function
atexit.register(cleanup_camera)


def signal_handler(sig, frame):
    """Handle termination signals"""
    print("\n\n✓ Shutting down gracefully...")
    cleanup_camera()
    sys.exit(0)


# Register signal handlers
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def get_camera():
    """Get or initialize camera"""
    global camera
    if camera is None or not camera.isOpened():
        camera = cv2.VideoCapture(config.CAMERA_INDEX)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    return camera


def generate_frames():
    """
    Generator function for video streaming
    Yields frames with emotion detection overlays
    """
    cam = get_camera()
    
    while True:
        success, frame = cam.read()
        if not success:
            break
        
        # Detect emotions
        results = detector.detect_emotions(frame)
        
        # Draw results
        annotated_frame = detector.draw_results(frame, results)
        
        # Save emotion data
        if results and config.TRACK_HISTORY:
            for face_data in results:
                emotion_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'emotion': face_data['dominant_emotion'],
                    'confidence': face_data['confidence'],
                    'all_emotions': face_data['emotions']
                }
                emotion_history.append(emotion_entry)
                
                # Keep history size limited
                if len(emotion_history) > config.HISTORY_MAX_SIZE:
                    emotion_history.pop(0)
        
        # Encode frame to JPEG
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        
        # Yield frame in multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/api/detect', methods=['POST'])
def detect_emotion_api():
    """
    API endpoint to detect emotion from uploaded image
    
    POST /api/detect
    Body: {"image": "base64_encoded_image"}
    
    Returns: {
        "faces": [
            {
                "emotion": "happy",
                "confidence": 0.85,
                "emotions": {...},
                "box": [x, y, w, h]
            }
        ]
    }
    """
    try:
        # Get image from request
        if 'image' in request.files:
            # File upload
            file = request.files['image']
            image_bytes = file.read()
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        elif 'image' in request.json:
            # Base64 encoded
            image_data = request.json['image']
            if 'base64,' in image_data:
                image_data = image_data.split('base64,')[1]
            image_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        else:
            return jsonify({'error': 'No image provided'}), 400
        
        # Detect emotions
        results = detector.detect_emotions(frame)
        
        # Format response
        faces = []
        for face_data in results:
            faces.append({
                'emotion': face_data['dominant_emotion'],
                'confidence': float(face_data['confidence']),
                'emotions': {k: float(v) for k, v in face_data['emotions'].items()},
                'box': list(face_data['box'])
            })
        
        return jsonify({
            'success': True,
            'faces': faces,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/emotions/current', methods=['GET'])
def get_current_emotions():
    """Get current emotion from webcam"""
    try:
        cam = get_camera()
        ret, frame = cam.read()
        
        if not ret:
            return jsonify({'error': 'Could not read from camera'}), 500
        
        results = detector.detect_emotions(frame)
        
        faces = []
        for face_data in results:
            faces.append({
                'emotion': face_data['dominant_emotion'],
                'confidence': float(face_data['confidence']),
                'emotions': {k: float(v) for k, v in face_data['emotions'].items()}
            })
        
        return jsonify({
            'success': True,
            'faces': faces,
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/emotions/history', methods=['GET'])
def get_emotion_history():
    """Get emotion history"""
    limit = request.args.get('limit', 100, type=int)
    return jsonify({
        'success': True,
        'history': emotion_history[-limit:],
        'total': len(emotion_history)
    })


@app.route('/api/emotions/stats', methods=['GET'])
def get_emotion_stats():
    """Get emotion statistics"""
    if not emotion_history:
        return jsonify({
            'success': True,
            'stats': {},
            'message': 'No data available'
        })
    
    # Calculate statistics
    emotion_counts = {}
    for entry in emotion_history:
        emotion = entry['emotion']
        emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
    
    total = len(emotion_history)
    emotion_percentages = {
        emotion: (count / total) * 100
        for emotion, count in emotion_counts.items()
    }
    
    # Most common emotion
    most_common = max(emotion_counts, key=emotion_counts.get)
    
    # Average confidence
    avg_confidence = sum(e['confidence'] for e in emotion_history) / total
    
    return jsonify({
        'success': True,
        'stats': {
            'total_detections': total,
            'emotion_counts': emotion_counts,
            'emotion_percentages': emotion_percentages,
            'most_common_emotion': most_common,
            'average_confidence': avg_confidence
        }
    })


@app.route('/api/emotions/timeline', methods=['GET'])
def get_emotion_timeline():
    """Get emotion timeline with pattern analysis"""
    minutes = int(request.args.get('minutes', 5))
    
    if not emotion_history:
        return jsonify({
            'success': True,
            'timeline': [],
            'patterns': {},
            'message': 'No data available'
        })
    
    # Filter emotions within time range
    now = datetime.now()
    cutoff_time = now - timedelta(minutes=minutes)
    
    timeline_data = []
    for entry in emotion_history:
        entry_time = datetime.fromisoformat(entry['timestamp'])
        if entry_time >= cutoff_time:
            timeline_data.append({
                'timestamp': entry['timestamp'],
                'emotion': entry['emotion'],
                'confidence': float(entry['confidence']),  # Convert to Python float
                'time_ago': str(now - entry_time).split('.')[0]
            })
    
    if not timeline_data:
        return jsonify({
            'success': True,
            'timeline': [],
            'patterns': {},
            'message': f'No data in last {minutes} minutes'
        })
    
    # Analyze patterns
    emotions = [e['emotion'] for e in timeline_data]
    
    # Mood swings detection
    mood_changes = 0
    positive_emotions = ['happy', 'surprise']
    negative_emotions = ['sad', 'angry', 'fear', 'disgust']
    
    for i in range(1, len(emotions)):
        prev_emotion = emotions[i-1]
        curr_emotion = emotions[i]
        
        # Detect swing from positive to negative or vice versa
        if (prev_emotion in positive_emotions and curr_emotion in negative_emotions) or \
           (prev_emotion in negative_emotions and curr_emotion in positive_emotions):
            mood_changes += 1
    
    # Stress pattern (high frequency of negative emotions)
    negative_count = sum(1 for e in emotions if e in negative_emotions)
    stress_level = (negative_count / len(emotions)) * 100 if emotions else 0
    
    # Emotional stability (less variation = more stable)
    unique_emotions = len(set(emotions))
    stability_score = max(0, 100 - (unique_emotions * 15) - (mood_changes * 10))
    
    # Dominant emotion in period
    emotion_freq = {}
    for e in emotions:
        emotion_freq[e] = emotion_freq.get(e, 0) + 1
    dominant = max(emotion_freq, key=emotion_freq.get) if emotion_freq else 'neutral'
    
    # Emotion sequence (simplified)
    emotion_sequence = ' → '.join([emotions[i] for i in range(0, len(emotions), max(1, len(emotions)//5))][:5])
    
    patterns = {
        'mood_swings': mood_changes,
        'stress_level': round(stress_level, 1),
        'stability_score': round(stability_score, 1),
        'dominant_emotion': dominant,
        'emotion_sequence': emotion_sequence,
        'total_changes': len(emotions),
        'analysis': get_pattern_analysis(mood_changes, stress_level, stability_score)
    }
    
    return jsonify({
        'success': True,
        'timeline': timeline_data,
        'patterns': patterns,
        'time_range_minutes': minutes
    })


def get_pattern_analysis(mood_swings, stress_level, stability_score):
    """Generate human-readable pattern analysis"""
    analysis = []
    
    if mood_swings > 3:
        analysis.append('⚠️ High mood variability detected')
    elif mood_swings == 0:
        analysis.append('✅ Stable emotional state')
    else:
        analysis.append('✓ Moderate mood stability')
    
    if stress_level > 60:
        analysis.append('😰 High stress indicators present')
    elif stress_level > 30:
        analysis.append('😐 Moderate stress levels')
    else:
        analysis.append('😊 Low stress indicators')
    
    if stability_score > 70:
        analysis.append('💚 Excellent emotional stability')
    elif stability_score > 40:
        analysis.append('💛 Good emotional balance')
    else:
        analysis.append('🧡 Consider relaxation techniques')
    
    return ' | '.join(analysis)


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify({
        'detection_method': config.DETECTION_METHOD,
        'confidence_threshold': config.CONFIDENCE_THRESHOLD,
        'fps': config.FPS,
        'resolution': [config.FRAME_WIDTH, config.FRAME_HEIGHT]
    })


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'detector': config.DETECTION_METHOD,
        'timestamp': datetime.now().isoformat()
    })


def main():
    """Run the Flask application"""
    print("=" * 60)
    print("EMOTION DETECTION WEB APPLICATION")
    print("=" * 60)
    print(f"\n🌐 Starting web server on http://{config.API_HOST}:{config.API_PORT}")
    print("\n📱 Available endpoints:")
    print(f"   • Web Interface: http://localhost:{config.API_PORT}/")
    print(f"   • Video Stream: http://localhost:{config.API_PORT}/video_feed")
    print(f"   • API Detect: POST http://localhost:{config.API_PORT}/api/detect")
    print(f"   • Current Emotions: GET http://localhost:{config.API_PORT}/api/emotions/current")
    print(f"   • History: GET http://localhost:{config.API_PORT}/api/emotions/history")
    print(f"   • Statistics: GET http://localhost:{config.API_PORT}/api/emotions/stats")
    print("\n⌨️  Press Ctrl+C to stop\n")
    
    app.run(
        host=config.API_HOST,
        port=config.API_PORT,
        debug=config.DEBUG_MODE,
        threaded=True
    )


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cleanup_camera()
