# Quick Start Guide

Get up and running in minutes!

## Installation

### 1. Install FFmpeg (Required)

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html and add to PATH

Verify installation:
```bash
ffmpeg -version
```

### 2. Install Python Dependencies

**Automated Setup (Recommended):**
```bash
chmod +x setup.sh
./setup.sh
```

**Manual Setup:**
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

## Usage

### Command Line (Easiest)

**Basic download:**
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 -o my_clip.mp4
```

**With cropping:**
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --start 45 --end 60 \
  --crop 100 100 500 400 \
  -o cropped_clip.mp4
```

**Multiple segments:**
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --segments 10 25 45 60 90 105
```

**Get video info:**
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID --info
```

### Python API

**Simple download:**
```python
from video_downloader import download_video_segment

download_video_segment(
    url='https://youtube.com/watch?v=VIDEO_ID',
    start_time=45,
    end_time=60,
    output_filename='clip'
)
```

**With post-processing:**
```python
from workflow import process_youtube_clip

process_youtube_clip(
    url='https://youtube.com/watch?v=VIDEO_ID',
    start=45,
    end=60,
    crop_coords=(100, 100, 500, 400),
    fade_in=0.5,
    fade_out=0.5,
    output='final_clip.mp4'
)
```

## Common Use Cases

### 1. Extract a Funny Moment
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --start 120 --end 135 \
  --fade-in 0.5 --fade-out 0.5 \
  -o funny_moment.mp4
```

### 2. Create a Tutorial Clip
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --start 300 --end 360 \
  --resize 1280 720 \
  -o tutorial_clip.mp4
```

### 3. Make a Sped-Up Preview
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --start 0 --end 60 \
  --speed 2.0 \
  -o quick_preview.mp4
```

### 4. Extract Multiple Highlights
```bash
python cli.py https://youtube.com/watch?v=VIDEO_ID \
  --segments 30 45 120 135 300 315 \
  -o highlights.mp4
```

## Tips & Tricks

### Finding Time Stamps
1. Play the YouTube video
2. Pause at the desired start point
3. Note the timestamp (e.g., 1:25 = 85 seconds)
4. Repeat for end point

### Quality vs Speed
- Use `best` format for highest quality
- Use `worstvideo+worstaudio` for fastest download
- Use `bestvideo[height<=720]` to limit to 720p

### Cropping Coordinates
To find crop coordinates:
1. Open video in a player
2. Take a screenshot
3. Open in an image editor to measure pixels
4. Use format: `--crop left top right bottom`

### Batch Processing
Create a script to process multiple videos:
```python
videos = [
    ('URL1', 45, 60, 'clip1.mp4'),
    ('URL2', 30, 45, 'clip2.mp4'),
    ('URL3', 90, 105, 'clip3.mp4'),
]

for url, start, end, output in videos:
    simple_download(url, start, end, output)
```

## Troubleshooting

**Error: "yt-dlp not found"**
- Make sure you activated the virtual environment
- Run: `pip install yt-dlp`

**Error: "FFmpeg not found"**
- Install FFmpeg and ensure it's in your PATH
- Test with: `ffmpeg -version`

**Error: "Video unavailable"**
- Check if URL is correct
- Video may be private or deleted
- Try with a different video

**Slow processing:**
- Post-processing (crop, resize) takes time
- Consider using smaller time ranges
- Use `--keep-temp` to debug intermediate files

**Out of memory:**
- Close other applications
- Process shorter segments
- Use ffmpeg-python instead of MoviePy for large videos

## Next Steps

- Explore `examples/` directory for more use cases
- Read `README.md` for full documentation
- Check module docstrings for API details
- Experiment with different format options

## Support

For issues or questions:
1. Check the full README.md
2. Review examples in `examples/`
3. Consult yt-dlp documentation: https://github.com/yt-dlp/yt-dlp

---

**Happy video editing! 🎬**
