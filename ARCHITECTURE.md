# Project Architecture & Technical Documentation

## Overview

This system efficiently downloads specific time segments from YouTube videos without downloading the entire video, then optionally applies post-processing edits.

## Key Innovation

**Traditional approach:**
1. Download entire 1-hour video (500MB)
2. Trim locally to 15 seconds
3. Result: Wasted bandwidth and time

**Our approach:**
1. Download only the 15-second segment (1-2MB)
2. Apply edits if needed
3. Result: 250x faster, minimal bandwidth

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Input                           │
│              (YouTube URL + Time Range)                     │
└────────────────────────┬────────────────────────────────────┘
                         │
                         v
┌─────────────────────────────────────────────────────────────┐
│                   video_downloader.py                       │
│              (yt-dlp with download_ranges)                  │
│                                                             │
│  • Validates time range                                     │
│  • Downloads ONLY specified segment                         │
│  • Forces keyframes for accuracy                            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         v
                  ┌──────┴──────┐
                  │  temp_file  │
                  └──────┬──────┘
                         │
                         v
┌─────────────────────────────────────────────────────────────┐
│                   post_processor.py                         │
│            (MoviePy + ffmpeg-python)                        │
│                                                             │
│  • Crop (if specified)                                      │
│  • Resize (if specified)                                    │
│  • Speed change (if specified)                              │
│  • Fade effects (if specified)                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         v
                  ┌──────┴──────┐
                  │ final_output│
                  └─────────────┘
```

## Module Breakdown

### 1. `video_downloader.py` (Core Download Engine)

**Purpose:** Efficient segment download using yt-dlp

**Key Functions:**
- `download_video_segment()` - Download single time range
- `download_multiple_segments()` - Download multiple ranges efficiently
- `get_video_info()` - Fetch metadata without downloading
- `validate_time_range()` - Ensure valid time ranges

**Critical Options:**
```python
'download_ranges': yt_dlp.utils.download_range_func(None, [(start, end)])
'force_keyframes_at_cuts': True  # Ensures frame-accurate cuts
```

**Why it works:**
- yt-dlp supports HTTP range requests
- Only downloads the byte range for specified time
- Keyframe forcing ensures precise timing

### 2. `post_processor.py` (Video Editing)

**Purpose:** Apply transformations to downloaded segments

**Two Implementations:**

**MoviePy (High-level):**
- Easier API
- Better for complex operations
- Loads entire video into memory
- Functions: `crop_video()`, `resize_video()`, `concatenate_clips()`

**ffmpeg-python (Low-level):**
- More control
- Better performance
- Streams data (low memory)
- Functions: `crop_with_ffmpeg()`, `add_watermark()`, `convert_format()`

**When to use which:**
- MoviePy: For most use cases, easier debugging
- ffmpeg-python: For large files, performance-critical operations

### 3. `workflow.py` (Pipeline Orchestration)

**Purpose:** Combine download and post-processing into single workflow

**Key Function:**
```python
process_youtube_clip(
    url, start, end,
    crop_coords, resize_to, fade_in, fade_out, speed,
    output, keep_temp
)
```

**Workflow Steps:**
1. Validate time range (avoid downloading invalid segments)
2. Download segment to temp file
3. Apply crop (if specified) → temp_cropped.mp4
4. Apply resize (if specified) → temp_resized.mp4
5. Apply speed change (if specified) → temp_speed.mp4
6. Apply fade effects (if specified) → temp_fade.mp4
7. Move final result to output location
8. Cleanup temp files (unless keep_temp=True)

**Design Decision:** Chain operations through temp files
- Pros: Easier debugging, can resume if crashed
- Cons: More disk I/O
- Alternative: Pipe operations (faster but less debuggable)

### 4. `cli.py` (Command-Line Interface)

**Purpose:** User-friendly command-line access

**Features:**
- Argument parsing with argparse
- Multiple operation modes (single, multiple segments, info)
- Intelligent defaults
- Comprehensive help text

**Usage Patterns:**
```bash
# Info mode (no download)
cli.py URL --info

# Simple mode (download only)
cli.py URL --start S --end E -o output.mp4

# Processing mode (download + edit)
cli.py URL --start S --end E --crop X1 Y1 X2 Y2 -o output.mp4

# Multiple segments mode
cli.py URL --segments S1 E1 S2 E2 ... 
```

## Technical Details

### Time Range Handling

**Input formats accepted:**
- Integer seconds: `45, 60`
- Float seconds: `45.5, 60.75`

**Internal representation:**
```python
download_ranges = yt_dlp.utils.download_range_func(None, [(start, end)])
```

**Accuracy considerations:**
- Videos use keyframes (I-frames) every N frames
- Without `force_keyframes_at_cuts`, cuts align to nearest keyframe
- With `force_keyframes_at_cuts`, yt-dlp adds keyframes at exact times
- Result: Frame-accurate cuts (within 1 frame)

### Format Selection

**Default:** `'best'`
- Single-file format (video+audio muxed)
- Good quality, simple

**Alternative:** `'bestvideo+bestaudio'`
- Separate streams, merged by yt-dlp
- Highest quality available
- Slightly slower

**Resolution limiting:** `'bestvideo[height<=720]+bestaudio'`
- Limits to 720p or lower
- Faster download, smaller file

### Post-Processing Pipeline

**Encoding chain:**
```
Download (source codec)
  → Decode to raw frames
  → Apply transformations (crop/resize/etc)
  → Re-encode (typically H.264/AAC)
  → Write to file
```

**Performance implications:**
- Each operation requires full decode/encode cycle
- Chaining operations through temp files means multiple cycles
- Alternative: Single-pass with ffmpeg filters (more complex)

**Codec choices:**
- Video: `libx264` (H.264) - universal compatibility
- Audio: `aac` - universal compatibility
- CRF: 23 (default) - good quality/size balance

### Memory Management

**MoviePy approach:**
```python
clip = VideoFileClip('input.mp4')  # Loads into memory
processed = clip.crop(...)          # In-memory processing
processed.write_videofile(...)      # Writes to disk
```
- Memory usage: ~30MB per minute of video
- Limitation: Large videos may cause OOM errors

**ffmpeg-python approach:**
```python
stream = ffmpeg.input('input.mp4')  # Stream reference
stream = ffmpeg.crop(stream, ...)   # Filter graph
ffmpeg.run(stream)                  # Streaming processing
```
- Memory usage: Constant (stream buffers)
- No practical size limitation

## Performance Characteristics

### Download Performance

**Factors affecting speed:**
1. Internet bandwidth (primary bottleneck)
2. YouTube server speed (varies by region)
3. Video encoding (some formats faster than others)

**Typical speeds:**
- 15-second clip: 2-5 seconds download
- 1-minute clip: 5-15 seconds download
- 5-minute clip: 20-60 seconds download

### Processing Performance

**Operation speeds (for 15-second 1080p clip):**
- Crop: 1-2 seconds
- Resize: 2-4 seconds
- Speed change: 1-3 seconds
- Fade effects: 1-2 seconds
- Concatenation (3 clips): 3-5 seconds

**CPU vs GPU:**
- Current implementation: CPU-only
- Possible optimization: GPU encoding (requires GPU-enabled FFmpeg)

## Error Handling

### Common Errors

**Network errors:**
```python
try:
    download_video_segment(url, start, end)
except yt_dlp.utils.DownloadError as e:
    # Handle: video unavailable, network issues, etc.
```

**Validation errors:**
```python
if not validate_time_range(start, end, url):
    raise ValueError("Invalid time range")
```

**Processing errors:**
```python
try:
    crop_video(input, output, x1, y1, x2, y2)
except Exception as e:
    # Handle: invalid coordinates, corrupted file, etc.
```

### Recovery Strategies

**Partial download recovery:**
- yt-dlp supports resume with `--continue`
- Not implemented by default (downloads typically fast)

**Temp file cleanup:**
```python
finally:
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            os.remove(temp_file)
```

## Scalability Considerations

### Single Video Processing
- Current: Synchronous, blocking
- Scales: Fine for interactive use
- Limitation: One video at a time

### Batch Processing
- Option 1: Sequential processing (simple, current)
- Option 2: Parallel with multiprocessing
- Option 3: Async with asyncio (for I/O-bound operations)

**Example parallel implementation:**
```python
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor(max_workers=4) as executor:
    futures = [executor.submit(download_video_segment, url, s, e) 
               for url, s, e in tasks]
    results = [f.result() for f in futures]
```

### Resource Limits

**Disk space:**
- Temp files can accumulate if crashes occur
- Mitigation: Cleanup in finally blocks
- Enhancement: Configurable temp directory

**Memory:**
- MoviePy operations load full video
- Mitigation: Use ffmpeg-python for large files
- Enhancement: Automatic method selection based on file size

**Network:**
- YouTube rate limits per IP
- Mitigation: Exponential backoff, respect robots.txt
- Enhancement: Configurable rate limiting

## Extension Points

### Adding New Operations

1. **New post-processing function:**
```python
def add_blur(input_file, output_file, strength):
    clip = VideoFileClip(input_file)
    blurred = clip.fl_image(lambda img: blur_function(img, strength))
    blurred.write_videofile(output_file)
```

2. **Integrate into workflow:**
```python
def process_youtube_clip(..., blur_strength=0, ...):
    # ... existing code ...
    if blur_strength > 0:
        current_file = add_blur(current_file, 'temp_blur.mp4', blur_strength)
```

3. **Add CLI argument:**
```python
parser.add_argument('--blur', type=float, default=0)
```

### Supporting Other Video Sources

**Current:** YouTube only (via yt-dlp)

**yt-dlp supports 1500+ sites:**
- Vimeo, Dailymotion, Twitch, etc.
- No code changes needed!
- Just pass different URLs

**Direct file URLs:**
```python
# Download from direct URL
download_video_segment('https://example.com/video.mp4', 10, 25)
```

## Testing Strategy

### Unit Tests (Not yet implemented)
```python
def test_download_segment():
    # Use a known stable video
    result = download_video_segment(TEST_URL, 0, 5)
    assert os.path.exists(result)
    assert get_video_duration(result) == 5
```

### Integration Tests
```python
def test_complete_workflow():
    result = process_youtube_clip(
        TEST_URL, 0, 10,
        crop_coords=(100, 100, 500, 400)
    )
    assert os.path.exists(result)
    assert get_video_dimensions(result) == (400, 300)
```

### Manual Testing
- Use `test_installation.py` to verify setup
- Use example scripts to test functionality
- Test with various video types (age-restricted, private, etc.)

## Future Enhancements

### Priority 1 (High value, low effort)
- [ ] Add progress bars with tqdm
- [ ] Implement caching for video info
- [ ] Add video preview/thumbnail extraction

### Priority 2 (High value, medium effort)
- [ ] Batch processing CLI support
- [ ] GUI interface (tkinter or PyQt)
- [ ] Subtitle extraction and overlay

### Priority 3 (Nice to have)
- [ ] GPU-accelerated encoding
- [ ] Cloud deployment (AWS Lambda)
- [ ] Web API with FastAPI

## Dependencies

### Core Dependencies
```
yt-dlp       - YouTube download engine
moviepy      - High-level video editing
ffmpeg-python - Low-level video processing
```

### System Dependencies
```
FFmpeg       - Video codec library (must be installed separately)
```

### Optional Dependencies
```
tqdm         - Progress bars
Pillow       - Image processing (for thumbnails)
```

## License & Credits

**yt-dlp:** https://github.com/yt-dlp/yt-dlp
- Unlicense (public domain)

**MoviePy:** https://github.com/Zulko/moviepy
- MIT License

**ffmpeg-python:** https://github.com/kkroening/ffmpeg-python
- Apache License 2.0

**FFmpeg:** https://ffmpeg.org
- LGPL 2.1+ or GPL 2+
