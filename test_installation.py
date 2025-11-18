"""
Test script to verify installation and basic functionality.

This script performs basic tests without requiring actual YouTube downloads.
"""

import sys
import subprocess


def check_python_version():
    """Check if Python version is 3.8 or higher."""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version is compatible")
        return True
    else:
        print("✗ Python 3.8 or higher required")
        return False


def check_module(module_name):
    """Check if a Python module is installed."""
    try:
        __import__(module_name)
        print(f"✓ {module_name} is installed")
        return True
    except ImportError:
        print(f"✗ {module_name} is NOT installed")
        return False


def check_ffmpeg():
    """Check if FFmpeg is installed and accessible."""
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✓ FFmpeg found: {version_line}")
            return True
        else:
            print("✗ FFmpeg command failed")
            return False
    except FileNotFoundError:
        print("✗ FFmpeg is NOT installed or not in PATH")
        return False
    except Exception as e:
        print(f"✗ Error checking FFmpeg: {e}")
        return False


def check_imports():
    """Check if our modules can be imported."""
    modules = ['video_downloader', 'post_processor', 'workflow', 'cli']
    all_ok = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module}.py can be imported")
        except ImportError as e:
            print(f"✗ {module}.py import failed: {e}")
            all_ok = False
        except Exception as e:
            print(f"⚠ {module}.py has issues: {e}")
            all_ok = False
    
    return all_ok


def main():
    print("=" * 60)
    print("YouTube Video Trimmer - Installation Test")
    print("=" * 60)
    print()
    
    results = []
    
    # Check Python version
    print("1. Checking Python version...")
    results.append(check_python_version())
    print()
    
    # Check required Python packages
    print("2. Checking required Python packages...")
    required_packages = ['yt_dlp', 'moviepy', 'ffmpeg']
    for package in required_packages:
        # Handle different import names
        import_name = package
        if package == 'ffmpeg':
            import_name = 'ffmpeg'  # ffmpeg-python imports as 'ffmpeg'
        results.append(check_module(import_name))
    print()
    
    # Check FFmpeg system installation
    print("3. Checking FFmpeg installation...")
    results.append(check_ffmpeg())
    print()
    
    # Check our modules
    print("4. Checking project modules...")
    results.append(check_imports())
    print()
    
    # Summary
    print("=" * 60)
    if all(results):
        print("✓ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("You're ready to use the system!")
        print()
        print("Try it out:")
        print("  python cli.py --help")
        print("  cd examples && python basic_download.py")
        return 0
    else:
        print("✗ SOME TESTS FAILED")
        print("=" * 60)
        print()
        print("Please fix the issues above before using the system.")
        print()
        print("Common fixes:")
        print("  - Install missing packages: pip install -r requirements.txt")
        print("  - Install FFmpeg:")
        print("    macOS: brew install ffmpeg")
        print("    Linux: sudo apt install ffmpeg")
        print("    Windows: Download from https://ffmpeg.org/download.html")
        return 1


if __name__ == '__main__':
    sys.exit(main())
