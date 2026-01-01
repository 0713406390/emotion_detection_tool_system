#!/bin/bash

# Installation script for Emotion Detection System

echo "=========================================="
echo "Emotion Detection System - Installation"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python --version 2>&1 | grep -Po '(?<=Python )(.+)')
required_version="3.7"

if [ -z "$python_version" ]; then
    echo "❌ Python is not installed!"
    echo "Please install Python 3.7 or higher from https://www.python.org/"
    exit 1
fi

echo "✓ Python $python_version found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing Python packages..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ All packages installed successfully"
else
    echo "❌ Error installing packages"
    exit 1
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p logs
mkdir -p models
mkdir -p static
mkdir -p templates

echo "✓ Directories created"

# Copy environment file
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created (please configure it)"
fi

# Test installation
echo ""
echo "Testing installation..."
python -c "import cv2, fer, flask; print('✓ Core packages working')"

if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ Installation Complete!"
    echo "=========================================="
    echo ""
    echo "To get started:"
    echo "1. Activate virtual environment:"
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        echo "   venv\\Scripts\\activate"
    else
        echo "   source venv/bin/activate"
    fi
    echo ""
    echo "2. Run basic detection:"
    echo "   python src/basic_detection.py"
    echo ""
    echo "3. Run virtual camera mode:"
    echo "   python src/virtual_camera_mode.py"
    echo ""
    echo "4. Run web interface:"
    echo "   python src/app.py"
    echo ""
else
    echo "❌ Installation test failed"
    exit 1
fi
