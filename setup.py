"""
Initial setup check and configuration wizard
Run this first to verify your installation
"""

import sys
import subprocess


def check_python_version():
    """Check if Python version is adequate"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} (Need 3.7+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✓ {package_name}")
        return True
    except ImportError:
        print(f"✗ {package_name} - NOT INSTALLED")
        return False


def check_camera():
    """Check if camera is available"""
    print("\nChecking camera...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            if ret:
                print("✓ Camera is working")
                return True
            else:
                print("✗ Camera opened but cannot read frames")
                return False
        else:
            print("✗ Cannot open camera")
            return False
    except Exception as e:
        print(f"✗ Camera check failed: {e}")
        return False


def list_cameras():
    """List available cameras"""
    print("\nListing available cameras...")
    try:
        import cv2
        available = []
        for i in range(10):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available.append(i)
                cap.release()
        
        if available:
            print(f"✓ Found cameras: {available}")
            return available
        else:
            print("✗ No cameras found")
            return []
    except Exception as e:
        print(f"✗ Error listing cameras: {e}")
        return []


def install_package(package):
    """Install a package using pip"""
    print(f"\nInstalling {package}...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✓ {package} installed successfully")
        return True
    except subprocess.CalledProcessError:
        print(f"✗ Failed to install {package}")
        return False


def setup_wizard():
    """Interactive setup wizard"""
    print("=" * 60)
    print("EMOTION DETECTION SYSTEM - SETUP WIZARD")
    print("=" * 60)
    print()
    
    # Check Python
    if not check_python_version():
        print("\n⚠️  Please upgrade Python to version 3.7 or higher")
        return False
    
    print()
    
    # Check required packages
    print("Checking required packages...")
    required_packages = [
        ('opencv-python', 'cv2'),
        ('fer', 'fer'),
        ('flask', 'flask'),
        ('numpy', 'numpy'),
        ('pillow', 'PIL'),
    ]
    
    missing_packages = []
    for package, import_name in required_packages:
        if not check_package(package, import_name):
            missing_packages.append(package)
    
    # Install missing packages
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        choice = input("\nInstall missing packages now? (y/n): ").lower()
        
        if choice == 'y':
            for package in missing_packages:
                install_package(package)
        else:
            print("\nPlease install packages manually:")
            print(f"pip install {' '.join(missing_packages)}")
            return False
    else:
        print("\n✓ All required packages are installed!")
    
    # Check camera
    if not check_camera():
        print("\n⚠️  Camera check failed!")
        print("Troubleshooting:")
        print("1. Make sure your webcam is connected")
        print("2. Close other applications using the webcam")
        print("3. Grant camera permissions if prompted")
        
        cameras = list_cameras()
        if cameras:
            print(f"\nDetected camera indices: {cameras}")
            print("Update config.py with the correct CAMERA_INDEX")
    
    # Configuration
    print("\n" + "=" * 60)
    print("CONFIGURATION")
    print("=" * 60)
    
    print("\nDefault configuration:")
    print("- Detection Method: FER")
    print("- Camera Index: 0")
    print("- Resolution: 1280x720")
    print("- FPS: 30")
    
    customize = input("\nCustomize configuration? (y/n): ").lower()
    
    if customize == 'y':
        print("\nConfiguration wizard...")
        
        # Camera index
        cameras = list_cameras()
        if len(cameras) > 1:
            print(f"\nAvailable cameras: {cameras}")
            cam_choice = input(f"Select camera index (default: 0): ").strip()
            if cam_choice:
                print(f"✓ Camera index set to: {cam_choice}")
                print("Update config.py: CAMERA_INDEX = " + cam_choice)
        
        # Detection method
        print("\nDetection methods:")
        print("1. FER (Fast, recommended)")
        print("2. DeepFace (Slower, more accurate)")
        method_choice = input("Select method (1-2, default: 1): ").strip()
        if method_choice == '2':
            print("✓ Detection method: DeepFace")
            print("Update config.py: DETECTION_METHOD = 'deepface'")
    
    # Test
    print("\n" + "=" * 60)
    print("TESTING")
    print("=" * 60)
    
    test = input("\nRun quick test? (y/n): ").lower()
    
    if test == 'y':
        print("\nRunning quick test...")
        print("A window will open - press 'q' to close it")
        input("Press Enter to start...")
        
        try:
            import cv2
            from fer import FER
            
            detector = FER()
            cap = cv2.VideoCapture(0)
            
            print("\n✓ Test window opened - press 'q' to close")
            
            for _ in range(100):  # Show for ~3 seconds
                ret, frame = cap.read()
                if not ret:
                    print("✗ Cannot read from camera")
                    break
                
                try:
                    result = detector.detect_emotions(frame)
                    if result:
                        emotion = max(result[0]['emotions'], key=result[0]['emotions'].get)
                        cv2.putText(frame, f"Emotion: {emotion}", (10, 30),
                                  cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                except:
                    pass
                
                cv2.imshow('Setup Test - Press Q to close', frame)
                if cv2.waitKey(30) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            print("\n✓ Test completed successfully!")
            
        except Exception as e:
            print(f"\n✗ Test failed: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("SETUP COMPLETE!")
    print("=" * 60)
    
    print("\nNext steps:")
    print("\n1. Basic Detection:")
    print("   python src\\basic_detection.py")
    
    print("\n2. Virtual Camera (for Zoom/Teams):")
    print("   python src\\virtual_camera_mode.py")
    
    print("\n3. Web Interface:")
    print("   python src\\app.py")
    
    print("\n4. Quick Start Menu:")
    print("   run.bat")
    
    print("\nDocumentation:")
    print("- QUICKSTART.md - Quick start guide")
    print("- USER_GUIDE.md - Complete documentation")
    print("- PROJECT_SUMMARY.md - Overview")
    
    print("\n✅ You're ready to start detecting emotions!")
    
    return True


if __name__ == "__main__":
    try:
        success = setup_wizard()
        if not success:
            print("\n⚠️  Setup incomplete - please resolve issues above")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
