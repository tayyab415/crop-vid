#!/bin/bash

# Installation and setup script for crop-vid

echo "=========================================="
echo "YouTube Video Trimmer - Setup Script"
echo "=========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo ""
    echo "⚠️  Warning: FFmpeg is not installed"
    echo "FFmpeg is required for video processing"
    echo ""
    echo "To install FFmpeg:"
    echo "  - macOS: brew install ffmpeg"
    echo "  - Linux: sudo apt install ffmpeg"
    echo "  - Windows: Download from https://ffmpeg.org/download.html"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ FFmpeg found: $(ffmpeg -version | head -n1)"
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install dependencies
echo "Installing Python packages..."
echo "This may take a few minutes..."
pip install -r requirements.txt

# Check installation
echo ""
echo "Verifying installation..."
python3 -c "import yt_dlp; print('✓ yt-dlp installed')" 2>&1
python3 -c "import moviepy; print('✓ moviepy installed')" 2>&1
python3 -c "import ffmpeg; print('✓ ffmpeg-python installed')" 2>&1

echo ""
echo "=========================================="
echo "✓ Setup complete!"
echo "=========================================="
echo ""
echo "To get started:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Try a simple download:"
echo "     python cli.py https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 -o clip.mp4"
echo ""
echo "  3. Or run an example:"
echo "     cd examples"
echo "     python basic_download.py"
echo ""
echo "For more help, see README.md"
echo ""
