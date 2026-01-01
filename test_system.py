"""
Test suite for Emotion Detection System
Run this to verify everything works
"""

import unittest
import sys
import os
import cv2
import numpy as np

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestImports(unittest.TestCase):
    """Test if all required packages are importable"""
    
    def test_opencv(self):
        """Test OpenCV import"""
        import cv2
        self.assertTrue(hasattr(cv2, '__version__'))
    
    def test_fer(self):
        """Test FER import"""
        from fer import FER
        self.assertTrue(FER is not None)
    
    def test_flask(self):
        """Test Flask import"""
        from flask import Flask
        self.assertTrue(Flask is not None)
    
    def test_numpy(self):
        """Test NumPy import"""
        import numpy as np
        self.assertTrue(np is not None)
    
    def test_pillow(self):
        """Test Pillow import"""
        from PIL import Image
        self.assertTrue(Image is not None)


class TestConfig(unittest.TestCase):
    """Test configuration"""
    
    def test_config_import(self):
        """Test config file import"""
        import config
        self.assertTrue(hasattr(config, 'DETECTION_METHOD'))
    
    def test_config_values(self):
        """Test config values are valid"""
        import config
        self.assertIn(config.DETECTION_METHOD, ['fer', 'deepface', 'mediapipe'])
        self.assertIsInstance(config.FPS, int)
        self.assertGreater(config.FPS, 0)


class TestEmotionDetector(unittest.TestCase):
    """Test emotion detector"""
    
    def setUp(self):
        """Set up test fixtures"""
        from src.emotion_detector import EmotionDetector
        self.detector = EmotionDetector(method='fer', use_mtcnn=False)
    
    def test_detector_initialization(self):
        """Test detector can be initialized"""
        self.assertIsNotNone(self.detector)
    
    def test_detect_on_dummy_image(self):
        """Test detection on a dummy image"""
        # Create a dummy image
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw a simple face
        cv2.circle(dummy_image, (320, 240), 100, (255, 255, 255), -1)
        cv2.circle(dummy_image, (280, 220), 20, (0, 0, 0), -1)
        cv2.circle(dummy_image, (360, 220), 20, (0, 0, 0), -1)
        cv2.ellipse(dummy_image, (320, 270), (40, 20), 0, 0, 180, (0, 0, 0), 2)
        
        # Try to detect (might not find face, but shouldn't crash)
        results = self.detector.detect_emotions(dummy_image)
        self.assertIsInstance(results, list)
    
    def test_emoji_mapping(self):
        """Test emoji mapping"""
        emoji = self.detector.get_emotion_emoji('happy')
        self.assertEqual(emoji, '😊')
    
    def test_draw_results(self):
        """Test drawing results"""
        dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
        dummy_results = []
        
        annotated = self.detector.draw_results(dummy_image, dummy_results)
        self.assertEqual(annotated.shape, dummy_image.shape)


class TestUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_format_emotion_text(self):
        """Test emotion text formatting"""
        from src.utils import format_emotion_text
        text = format_emotion_text('happy', 0.85, include_emoji=True)
        self.assertIn('happy', text.lower())
    
    def test_create_fps_counter(self):
        """Test FPS counter"""
        from src.utils import create_fps_counter
        counter = create_fps_counter()
        self.assertTrue(hasattr(counter, 'update'))
        self.assertTrue(hasattr(counter, 'get_fps'))
    
    def test_resize_with_aspect_ratio(self):
        """Test image resizing"""
        from src.utils import resize_with_aspect_ratio
        img = np.zeros((100, 200, 3), dtype=np.uint8)
        resized = resize_with_aspect_ratio(img, width=100)
        self.assertEqual(resized.shape[1], 100)


class TestCamera(unittest.TestCase):
    """Test camera access"""
    
    def test_camera_available(self):
        """Test if at least one camera is available"""
        from src.utils import check_camera_available
        # Test first 3 indices
        available = any(check_camera_available(i) for i in range(3))
        if not available:
            self.skipTest("No camera available for testing")
    
    def test_list_cameras(self):
        """Test camera listing"""
        from src.utils import list_available_cameras
        cameras = list_available_cameras(max_test=3)
        self.assertIsInstance(cameras, list)


def run_tests():
    """Run all tests"""
    print("=" * 60)
    print("EMOTION DETECTION SYSTEM - TEST SUITE")
    print("=" * 60)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestImports))
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestEmotionDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestUtils))
    suite.addTests(loader.loadTestsFromTestCase(TestCamera))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✅ All tests passed!")
        return True
    else:
        print("\n❌ Some tests failed")
        return False


if __name__ == "__main__":
    try:
        success = run_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
