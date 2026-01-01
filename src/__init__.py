# Emotion Detection System - Module Initializer
# This file makes the src directory a proper Python package

from .emotion_detector import EmotionDetector
from . import utils

__version__ = '1.0.0'
__author__ = 'Emotion Detection Team'

__all__ = ['EmotionDetector', 'utils']
