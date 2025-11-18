# Complete Usage Guide

This guide covers all aspects of using the YouTube Video Trimmer system.

## Table of Contents
1. [Installation](#installation)
2. [Basic Usage](#basic-usage)
3. [Command-Line Interface](#command-line-interface)
4. [Python API](#python-api)
5. [Advanced Features](#advanced-features)
6. [Troubleshooting](#troubleshooting)
7. [Best Practices](#best-practices)

## Installation

### Prerequisites
- Python 3.8 or higher
- FFmpeg installed on your system

### Quick Install
```bash
./setup.sh
```

### Manual Install
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Verify Installation
```bash
python test_installation.py
```

## Basic Usage

### Simplest Possible Use Case

**Download a 15-second clip:**
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 -o clip.mp4
```

That's it! The video segment will be downloaded to `clip.mp4`.

## Command-Line Interface

### Getting Help
```bash
python cli.py --help
```

### Video Information
Get video metadata without downloading:
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID --info
```

Output:
```
Title: Example Video Title
Duration: 600 seconds (10:00)
Uploader: Channel Name
Views: 1,234,567
```

### Simple Download
Download a time segment:
```bash
python cli.py URL --start START --end END -o output.mp4
```

**Example:**
```bash
python cli.py https://youtube.com/watch?v=dQw4w9WgXcQ \
  --start 45 --end 60 \
  -o my_clip.mp4
```

### Download with Cropping
```bash
python cli.py URL --start 45 --end 60 \
  --crop 100 100 500 400 \
  -o cropped.mp4
```

Crop coordinates format: `left top right bottom` (in pixels)

### Download with Resizing
```bash
python cli.py URL --start 45 --end 60 \
  --resize 1280 720 \
  -o resized.mp4
```

Resize format: `width height` (in pixels)

### Download with Fade Effects
```bash
python cli.py URL --start 45 --end 60 \
  --fade-in 0.5 --fade-out 0.5 \
  -o faded.mp4
```

Duration in seconds (0.5 = half second)

### Download with Speed Change
```bash
python cli.py URL --start 45 --end 60 \
  --speed 2.0 \
  -o fast.mp4
```

Speed factors:
- `2.0` = 2x speed (twice as fast)
- `0.5` = half speed (slow motion)
- `1.5` = 1.5x speed

### Multiple Segments
Download multiple clips from the same video:
```bash
python cli.py URL --segments 10 25 45 60 90 105
```

This downloads:
- Clip 1: 10s to 25s
- Clip 2: 45s to 60s  
- Clip 3: 90s to 105s

Output files: `output_001.mp4`, `output_002.mp4`, `output_003.mp4`

### Combined Operations
Use multiple operations together:
```bash
python cli.py URL --start 45 --end 60 \
  --crop 100 100 500 400 \
  --resize 640 480 \
  --fade-in 0.5 \
  --fade-out 0.5 \
  --speed 1.5 \
  -o final.mp4
```

### Keep Temporary Files
For debugging, keep intermediate files:
```bash
python cli.py URL --start 45 --end 60 \
  --crop 100 100 500 400 \
  --keep-temp \
  -o output.mp4
```

Temp files: `temp_download.*`, `temp_cropped.mp4`, etc.

## Python API

### Import Modules
```python
from video_downloader import download_video_segment, download_multiple_segments, get_video_info
from post_processor import crop_video, resize_video, concatenate_clips
from workflow import process_youtube_clip, simple_download
```

### Simple Download
```python
download_video_segment(
    url='https://youtube.com/watch?v=VIDEO_ID',
    start_time=45,
    end_time=60,
    output_filename='clip'
)
```

### Get Video Info
```python
info = get_video_info('https://youtube.com/watch?v=VIDEO_ID')
print(f"Title: {info['title']}")
print(f"Duration: {info['duration']} seconds")
```

### Download Multiple Segments
```python
time_ranges = [(10, 25), (45, 60), (90, 105)]
files = download_multiple_segments(
    url='https://youtube.com/watch?v=VIDEO_ID',
    time_ranges=time_ranges,
    output_pattern='clip'
)
```

### Complete Workflow
```python
process_youtube_clip(
    url='https://youtube.com/watch?v=VIDEO_ID',
    start=45,
    end=60,
    crop_coords=(100, 100, 500, 400),  # Optional
    resize_to=(1280, 720),              # Optional
    fade_in=0.5,                        # Optional
    fade_out=0.5,                       # Optional
    speed=1.5,                          # Optional
    output='final.mp4',
    keep_temp=False
)
```

### Post-Processing Only
If you already have a video file:

```python
from post_processor import crop_video, resize_video

# Crop existing video
crop_video('input.mp4', 'cropped.mp4', 100, 100, 500, 400)

# Resize existing video
resize_video('input.mp4', 'resized.mp4', 1280, 720)
```

### Concatenate Multiple Clips
```python
from post_processor import concatenate_clips

files = ['clip1.mp4', 'clip2.mp4', 'clip3.mp4']
concatenate_clips(files, 'combined.mp4')
```

## Advanced Features

### Custom Format Selection

**Best quality (separate video+audio streams):**
```python
download_video_segment(
    url=URL,
    start_time=45,
    end_time=60,
    format_spec='bestvideo+bestaudio',
    output_filename='clip'
)
```

**Limit to 720p:**
```python
download_video_segment(
    url=URL,
    start_time=45,
    end_time=60,
    format_spec='bestvideo[height<=720]+bestaudio',
    output_filename='clip'
)
```

**Smallest file size:**
```python
download_video_segment(
    url=URL,
    start_time=45,
    end_time=60,
    format_spec='worstvideo+worstaudio',
    output_filename='clip'
)
```

### Using FFmpeg Directly

For better performance on large files:

```python
from post_processor import crop_with_ffmpeg

# Faster than MoviePy for simple crops
crop_with_ffmpeg(
    input_file='input.mp4',
    output_file='cropped.mp4',
    width=640,
    height=480,
    x=100,
    y=100
)
```

### Extract Audio Only
```python
from post_processor import extract_audio

extract_audio('video.mp4', 'audio.mp3')
```

### Add Watermark
```python
from post_processor import add_watermark

add_watermark(
    video_file='input.mp4',
    watermark_file='logo.png',
    output_file='watermarked.mp4',
    x=10,  # Position from left
    y=10   # Position from top
)
```

### Batch Processing

Process multiple videos in a loop:

```python
from workflow import simple_download

videos = [
    ('https://youtube.com/watch?v=VIDEO1', 45, 60, 'clip1.mp4'),
    ('https://youtube.com/watch?v=VIDEO2', 30, 45, 'clip2.mp4'),
    ('https://youtube.com/watch?v=VIDEO3', 90, 105, 'clip3.mp4'),
]

for url, start, end, output in videos:
    try:
        simple_download(url, start, end, output)
        print(f"✓ {output}")
    except Exception as e:
        print(f"✗ Failed: {e}")
```

### Parallel Processing

Process multiple videos simultaneously:

```python
from concurrent.futures import ThreadPoolExecutor
from workflow import simple_download

def download_clip(args):
    url, start, end, output = args
    return simple_download(url, start, end, output)

videos = [
    ('URL1', 45, 60, 'clip1.mp4'),
    ('URL2', 30, 45, 'clip2.mp4'),
    ('URL3', 90, 105, 'clip3.mp4'),
]

with ThreadPoolExecutor(max_workers=3) as executor:
    results = executor.map(download_clip, videos)
```

## Troubleshooting

### Video Download Fails

**Error: "Video unavailable"**
- Check if URL is correct
- Video may be private, deleted, or region-restricted
- Try with a different video

**Error: "HTTP Error 429: Too Many Requests"**
- YouTube rate limiting
- Wait a few minutes and try again
- Use a different IP address

### FFmpeg Errors

**Error: "ffmpeg: command not found"**
```bash
# Install FFmpeg
# macOS:
brew install ffmpeg

# Linux:
sudo apt install ffmpeg

# Verify:
ffmpeg -version
```

**Error: "Codec not supported"**
- Some videos use exotic codecs
- Solution: Convert to standard format first
```python
from post_processor import convert_format
convert_format('input.mp4', 'output.mp4', video_codec='libx264')
```

### Memory Issues

**Error: "MemoryError" or system slows down**
- MoviePy loads entire video into RAM
- Solution 1: Use ffmpeg-python instead
```python
from post_processor import crop_with_ffmpeg
crop_with_ffmpeg('input.mp4', 'output.mp4', 640, 480, 0, 0)
```
- Solution 2: Process shorter segments
- Solution 3: Close other applications

### Time Range Errors

**Warning: "End time exceeds video duration"**
- Check actual video duration first:
```bash
python cli.py URL --info
```

**Video cuts are not accurate**
- This is rare; system uses `force_keyframes_at_cuts`
- If it happens, try adjusting times by ±1 second

### Quality Issues

**Video looks blurry after processing**
- Post-processing re-encodes video
- Solution: Use higher quality settings
```python
from post_processor import convert_format
convert_format('input.mp4', 'output.mp4', crf=18)  # Lower CRF = higher quality
```

**Audio is out of sync**
- Rare issue with some formats
- Solution: Re-encode with specific settings
```python
download_video_segment(
    url=URL, start=45, end=60,
    format_spec='bestvideo+bestaudio'  # Separate streams
)
```

## Best Practices

### 1. Check Video Info First
```bash
python cli.py URL --info
```
Verify duration and get video details before downloading.

### 2. Start Simple, Add Complexity
```bash
# First: Just download
python cli.py URL --start 45 --end 60 -o test.mp4

# Then: Add post-processing
python cli.py URL --start 45 --end 60 --crop 100 100 500 400 -o test.mp4
```

### 3. Use Appropriate Formats
- For quick tests: `'worst'` format (small, fast)
- For final output: `'best'` format (high quality)
- For specific needs: Custom format selection

### 4. Keep Temp Files While Debugging
```bash
python cli.py URL --start 45 --end 60 --crop 100 100 500 400 --keep-temp -o output.mp4
```
Inspect intermediate files to identify issues.

### 5. Batch Similar Operations
Process all crops together, all resizes together, etc.

### 6. Validate Coordinates Before Cropping
Open video in a player, take screenshot, measure in image editor.

### 7. Use Virtual Environment
Always activate venv before running:
```bash
source venv/bin/activate
```

### 8. Monitor Disk Space
Temp files can accumulate if process crashes. Clean periodically:
```bash
rm temp_*.mp4
```

### 9. Test with Short Clips First
Don't start with a 10-minute segment. Test with 5-10 seconds.

### 10. Save Your Workflows
Create scripts for repeated operations:
```python
# my_workflow.py
from workflow import process_youtube_clip

process_youtube_clip(
    url=URL,
    start=45,
    end=60,
    crop_coords=(100, 100, 500, 400),
    resize_to=(1280, 720),
    output='final.mp4'
)
```

## Performance Tips

### Faster Downloads
- Use `'worst'` format for testing
- Download shorter segments
- Check your internet connection

### Faster Processing
- Use ffmpeg-python for simple operations
- Process at lower resolution if acceptable
- Avoid unnecessary operations

### Resource Usage
- One operation at a time for low-end systems
- Parallel processing for multi-core systems
- Close other applications during processing

## Common Workflows

### Workflow 1: Extract Highlight
```bash
# Get video info
python cli.py URL --info

# Download highlight with fades
python cli.py URL --start 120 --end 135 \
  --fade-in 0.5 --fade-out 0.5 \
  -o highlight.mp4
```

### Workflow 2: Create Tutorial Clip
```bash
# Download and resize for social media
python cli.py URL --start 300 --end 360 \
  --resize 1280 720 \
  -o tutorial.mp4
```

### Workflow 3: Make Compilation
```python
# Download multiple clips
from video_downloader import download_multiple_segments

files = download_multiple_segments(
    url=URL,
    time_ranges=[(10, 25), (45, 60), (90, 105)],
    output_pattern='clip'
)

# Concatenate
from post_processor import concatenate_clips
concatenate_clips(files, 'compilation.mp4')
```

### Workflow 4: Extract and Edit
```python
# Download segment
from workflow import process_youtube_clip

process_youtube_clip(
    url=URL,
    start=45,
    end=60,
    crop_coords=(100, 50, 600, 450),
    resize_to=(640, 360),
    fade_in=0.5,
    fade_out=0.5,
    speed=1.5,
    output='edited.mp4'
)
```

## Getting Help

1. **Check documentation:**
   - `README.md` - Overview
   - `QUICKSTART.md` - Quick start guide
   - `ARCHITECTURE.md` - Technical details

2. **Run examples:**
   ```bash
   cd examples
   python basic_download.py
   ```

3. **Test installation:**
   ```bash
   python test_installation.py
   ```

4. **CLI help:**
   ```bash
   python cli.py --help
   ```

5. **Check module docstrings:**
   ```python
   from video_downloader import download_video_segment
   help(download_video_segment)
   ```

## What's Next?

- Explore the `examples/` directory
- Read `ARCHITECTURE.md` for technical details
- Customize workflows for your needs
- Report issues or contribute improvements

---

**Happy video editing! 🎬**
