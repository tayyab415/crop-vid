# YouTube Video Trimming & Editing System

A Python system that downloads **only specific time segments** from YouTube videos (without downloading the entire video), then optionally applies edits like cropping, resizing, and concatenation.

## 🎯 Key Features

- **Efficient segment downloads**: Download 10-15 second clips in seconds (1-2MB instead of 500MB)
- **Frame-accurate cuts**: Uses keyframe forcing for precise timing
- **Post-processing**: Crop, resize, concatenate, and more
- **Multiple segments**: Download multiple clips from the same video
- **CLI & API**: Use as a command-line tool or Python library

## 📋 Requirements

### System Requirements
FFmpeg must be installed on your system:

- **Linux**: `sudo apt install ffmpeg`
- **macOS**: `brew install ffmpeg`
- **Windows**: Download from https://ffmpeg.org/download.html

### Python Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install yt-dlp moviepy ffmpeg-python
```

## 🚀 Quick Start

### Basic Usage (Python API)

```python
from video_downloader import download_video_segment

# Download a 15-second clip (from 45s to 60s)
download_video_segment(
    url='https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    start_time=45,
    end_time=60,
    output_filename='my_clip'
)
```

### With Post-Processing

```python
from workflow import process_youtube_clip

# Download and crop a segment
process_youtube_clip(
    url='https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    start=45,
    end=60,
    crop_coords=(100, 100, 500, 400),  # (x1, y1, x2, y2)
    output='final_clip.mp4'
)
```

### Command-Line Interface

```bash
# Basic download
python cli.py https://www.youtube.com/watch?v=VIDEO_ID --start 45 --end 60 -o clip.mp4

# With cropping
python cli.py https://www.youtube.com/watch?v=VIDEO_ID --start 45 --end 60 --crop 100 100 500 400 -o clip.mp4

# Multiple segments
python cli.py https://www.youtube.com/watch?v=VIDEO_ID --segments 10 25 45 60 90 105
```

## 📁 Project Structure

```
crop-vid/
├── video_downloader.py    # Core yt-dlp download functions
├── post_processor.py      # MoviePy/FFmpeg editing functions
├── workflow.py            # Complete workflow integration
├── cli.py                 # Command-line interface
├── examples/              # Example scripts
│   ├── basic_download.py
│   ├── multiple_segments.py
│   └── advanced_processing.py
├── requirements.txt
└── README.md
```

## 📖 Documentation

### Download Functions

#### `download_video_segment(url, start_time, end_time, output_filename)`
Downloads a single time range from a YouTube video.

**Parameters:**
- `url` (str): YouTube video URL
- `start_time` (int/float): Start time in seconds
- `end_time` (int/float): End time in seconds
- `output_filename` (str): Output filename without extension

#### `download_multiple_segments(url, time_ranges, output_pattern)`
Downloads multiple time ranges from the same video.

**Parameters:**
- `url` (str): YouTube video URL
- `time_ranges` (list): List of tuples `[(start1, end1), (start2, end2), ...]`
- `output_pattern` (str): Output filename pattern (will add numbers)

### Post-Processing Functions

#### `crop_video(input_file, output_file, x1, y1, x2, y2)`
Crops video to specified rectangle.

#### `resize_video(input_file, output_file, width, height)`
Resizes video to specific dimensions.

#### `concatenate_clips(input_files, output_file)`
Joins multiple video clips together.

### Complete Workflow

#### `process_youtube_clip(url, start, end, crop_coords, output)`
Downloads segment and optionally applies cropping.

**Parameters:**
- `url` (str): YouTube URL
- `start` (int/float): Start time in seconds
- `end` (int/float): End time in seconds
- `crop_coords` (tuple, optional): `(x1, y1, x2, y2)` for cropping
- `output` (str): Final output filename

## 🔧 Advanced Usage

### Custom Format Selection

```python
from video_downloader import download_video_segment_custom

download_video_segment_custom(
    url='https://www.youtube.com/watch?v=VIDEO_ID',
    start_time=45,
    end_time=60,
    format_spec='bestvideo[height<=720]+bestaudio/best[height<=720]',
    output_filename='clip_720p'
)
```

### Error Handling

```python
try:
    download_video_segment(url, start, end, 'output')
except Exception as e:
    print(f"Download failed: {e}")
```

## ⚡ Performance

- **10-15 second clip from 1-hour video**: ~1-2MB download (250x faster than full download)
- **Download speed**: 2-5 seconds for short clips (depends on internet speed)
- **Post-processing**: 1-5 seconds for crop/resize operations

## 🐛 Troubleshooting

### FFmpeg not found
Ensure FFmpeg is installed and in your system PATH. Test with: `ffmpeg -version`

### Age-restricted videos
Some videos may require authentication. Add cookies:
```python
ydl_opts = {
    'cookiefile': 'cookies.txt',  # Export from browser
    # ... other options
}
```

### Memory issues with MoviePy
For large videos, use ffmpeg-python instead of MoviePy to avoid loading entire video into RAM.

## 📚 Resources

- **yt-dlp**: https://github.com/yt-dlp/yt-dlp
- **MoviePy**: https://zulko.github.io/moviepy/
- **ffmpeg-python**: https://github.com/kkroening/ffmpeg-python
- **FFmpeg**: https://ffmpeg.org/documentation.html

## 📄 License

MIT License - feel free to use for any purpose.
