@echo off
REM Installation script for Emotion Detection System (Windows)

echo ==========================================
echo Emotion Detection System - Installation
echo ==========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed!
    echo Please install Python 3.7 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo Python found!
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

if errorlevel 1 (
    echo Error: Failed to create virtual environment
    pause
    exit /b 1
)

echo Virtual environment created!
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo Installing required packages...
echo This may take a few minutes...
pip install -r requirements.txt

if errorlevel 1 (
    echo Error: Failed to install packages
    pause
    exit /b 1
)

echo Packages installed successfully!
echo.

REM Create directories
echo Creating directories...
if not exist logs mkdir logs
if not exist models mkdir models
if not exist static mkdir static
if not exist templates mkdir templates
if not exist src mkdir src

echo Directories created!
echo.

REM Copy environment file
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo Please configure the .env file with your settings
)

REM Test installation
echo Testing installation...
python -c "import cv2, fer, flask; print('Core packages working!')"

if errorlevel 1 (
    echo Warning: Some packages may not be working correctly
) else (
    echo All packages are working!
)

echo.
echo ==========================================
echo Installation Complete!
echo ==========================================
echo.
echo To get started:
echo.
echo 1. Activate virtual environment:
echo    venv\Scripts\activate
echo.
echo 2. Run basic detection:
echo    python src\basic_detection.py
echo.
echo 3. Run virtual camera mode:
echo    python src\virtual_camera_mode.py
echo.
echo 4. Run web interface:
echo    python src\app.py
echo.
echo For virtual camera support on Windows:
echo - Install OBS Studio: https://obsproject.com/download
echo - Or install OBS Virtual Camera driver
echo.
pause
