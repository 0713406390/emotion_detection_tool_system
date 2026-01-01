"""
Production Configuration for Emotion Detection System
Use this configuration when deploying to production environments
"""

import os
from datetime import timedelta

class ProductionConfig:
    """Production configuration"""
    
    # Flask settings
    DEBUG = False
    TESTING = False
    ENV = 'production'
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'CHANGE-THIS-TO-RANDOM-SECRET-KEY-IN-PRODUCTION'
    
    # Session configuration
    SESSION_COOKIE_SECURE = True  # Only send cookies over HTTPS
    SESSION_COOKIE_HTTPONLY = True  # Prevent JavaScript access to cookies
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'https://yourdomain.com').split(',')
    CORS_SUPPORTS_CREDENTIALS = True
    
    # Detection settings
    DETECTION_METHOD = os.environ.get('DETECTION_METHOD', 'deepface')
    USE_MTCNN = os.environ.get('USE_MTCNN', 'True').lower() == 'true'
    CONFIDENCE_THRESHOLD = float(os.environ.get('CONFIDENCE_THRESHOLD', '0.5'))
    
    # Camera settings (Note: may not work in serverless environments)
    CAMERA_INDEX = int(os.environ.get('CAMERA_INDEX', '0'))
    FPS = int(os.environ.get('FPS', '30'))
    FRAME_WIDTH = int(os.environ.get('FRAME_WIDTH', '1280'))
    FRAME_HEIGHT = int(os.environ.get('FRAME_HEIGHT', '720'))
    
    # Display settings
    SHOW_BOUNDING_BOX = os.environ.get('SHOW_BOUNDING_BOX', 'True').lower() == 'true'
    SHOW_CONFIDENCE = os.environ.get('SHOW_CONFIDENCE', 'True').lower() == 'true'
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Database (if you add database support later)
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///emotions.db')
    # SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SQLALCHEMY_ECHO = False
    
    # API Rate Limiting (if you add flask-limiter)
    # RATELIMIT_STORAGE_URL = os.environ.get('REDIS_URL', 'memory://')
    # RATELIMIT_DEFAULT = "200 per day, 50 per hour"
    
    # File Upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif']
    
    # Performance
    SEND_FILE_MAX_AGE_DEFAULT = 31536000  # 1 year cache for static files
    
    # Error handling
    PROPAGATE_EXCEPTIONS = False
    TRAP_HTTP_EXCEPTIONS = True
    
    @staticmethod
    def init_app(app):
        """Initialize application for production"""
        
        # Configure logging
        import logging
        from logging.handlers import RotatingFileHandler, SysLogHandler
        
        # File handler
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler(
            'logs/emotion_detection.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(ProductionConfig.LOG_FORMAT))
        file_handler.setLevel(getattr(logging, ProductionConfig.LOG_LEVEL))
        app.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(ProductionConfig.LOG_FORMAT))
        console_handler.setLevel(getattr(logging, ProductionConfig.LOG_LEVEL))
        app.logger.addHandler(console_handler)
        
        app.logger.setLevel(getattr(logging, ProductionConfig.LOG_LEVEL))
        app.logger.info('Emotion Detection System startup (Production Mode)')


class DevelopmentConfig:
    """Development configuration"""
    
    DEBUG = True
    TESTING = False
    ENV = 'development'
    
    # Detection settings (from config.py)
    DETECTION_METHOD = 'deepface'
    USE_MTCNN = True
    CONFIDENCE_THRESHOLD = 0.5
    
    # Camera settings
    CAMERA_INDEX = 0
    FPS = 30
    FRAME_WIDTH = 1280
    FRAME_HEIGHT = 720
    
    # Display settings
    SHOW_BOUNDING_BOX = True
    SHOW_CONFIDENCE = True
    BOX_COLOR = (0, 255, 0)
    TEXT_COLOR = (0, 255, 0)
    BOX_THICKNESS = 2
    FONT_SCALE = 0.9
    
    # CORS (allow all in development)
    CORS_ORIGINS = '*'


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on FLASK_ENV environment variable"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
