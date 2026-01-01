@echo off
REM Quick Start Script for Windows

echo ==========================================
echo Emotion Detection System - Quick Start
echo ==========================================
echo.
echo Select mode:
echo 1. Basic Webcam Detection
echo 2. Virtual Camera (for Zoom/Teams)
echo 3. Web Interface
echo 4. Desktop Overlay
echo 5. Run Tests
echo.

set /p choice="Enter your choice (1-5): "

REM Activate virtual environment
call venv\Scripts\activate.bat

if "%choice%"=="1" (
    echo.
    echo Starting Basic Webcam Detection...
    echo Press 'Q' to quit
    echo.
    python src\basic_detection.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Virtual Camera Mode...
    echo This will create a virtual camera for video calls
    echo.
    python src\virtual_camera_mode.py
) else if "%choice%"=="3" (
    echo.
    echo Starting Web Interface...
    echo Open http://localhost:5000 in your browser
    echo.
    python src\app.py
) else if "%choice%"=="4" (
    echo.
    echo Starting Desktop Overlay...
    echo.
    python src\overlay_mode.py
) else if "%choice%"=="5" (
    echo.
    echo Running tests...
    echo.
    python src\emotion_detector.py
) else (
    echo Invalid choice!
)

pause
