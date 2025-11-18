# Examples Directory

This directory contains example scripts demonstrating various use cases for the YouTube video trimming and editing system.

## Running Examples

Before running any examples, make sure you:
1. Install dependencies: `pip install -r ../requirements.txt`
2. Have FFmpeg installed on your system
3. Replace example URLs with real YouTube video URLs

## Available Examples

### 1. `basic_download.py`
**Simplest use case** - Download a single time segment without any post-processing.

```bash
python basic_download.py
```

**What it does:**
- Fetches video information
- Downloads a 15-second clip (45s to 60s)
- Shows the efficiency gain (1-2MB vs full video)

### 2. `multiple_segments.py`
Download multiple time ranges from the same video and optionally concatenate them.

```bash
python multiple_segments.py
```

**What it does:**
- Downloads 3 different segments from the same video
- Concatenates them into a single video file
- More efficient than separate downloads

### 3. `advanced_processing.py`
Demonstrates all post-processing options in separate examples.

```bash
python advanced_processing.py
```

**What it does:**
- Example 1: Download and crop to specific rectangle
- Example 2: Download and resize to 720p
- Example 3: Add fade in/out effects
- Example 4: Change playback speed (2x)
- Example 5: Combined workflow with all options

### 4. `ffmpeg_examples.py`
Shows how to use lower-level ffmpeg operations for advanced control.

```bash
python ffmpeg_examples.py
```

**What it does:**
- Fast cropping with ffmpeg-python
- Extract audio from video
- Convert format with custom quality settings
- Add watermark overlay (optional)

### 5. `highlight_reel.py`
Create a highlight reel by downloading clips from multiple videos and combining them.

```bash
python highlight_reel.py
```

**What it does:**
- Downloads multiple clips from different videos
- Adds fade transitions to each clip
- Concatenates into a single highlight reel
- Cleans up temporary files

## Modifying Examples

All examples use placeholder URLs. To use them:

1. Replace `VIDEO_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'` with your own URL
2. Adjust time ranges (start/end) based on your video's duration
3. Modify post-processing parameters as needed

## Common Parameters

### Time Ranges
```python
start_time=45    # Start at 45 seconds
end_time=60      # End at 60 seconds
```

### Crop Coordinates
```python
crop_coords=(x1, y1, x2, y2)  # (left, top, right, bottom)
crop_coords=(100, 100, 500, 400)  # Example
```

### Resize Dimensions
```python
resize_to=(width, height)
resize_to=(1280, 720)  # 720p
resize_to=(1920, 1080)  # 1080p
```

### Speed Factor
```python
speed=1.0   # Normal speed
speed=2.0   # 2x speed (faster)
speed=0.5   # Half speed (slower)
```

### Fade Effects
```python
fade_in=0.5   # 0.5 second fade in
fade_out=0.5  # 0.5 second fade out
```

## Troubleshooting

### Video Not Found / 404 Error
- Make sure the YouTube URL is valid and publicly accessible
- Some videos may be region-restricted or age-restricted

### FFmpeg Errors
- Ensure FFmpeg is installed: `ffmpeg -version`
- Check that input/output file paths are valid

### Memory Issues
- For large videos or long segments, consider using ffmpeg-python instead of MoviePy
- Close other applications to free up RAM

### Slow Processing
- Post-processing operations are CPU-intensive
- Consider reducing resolution or using lower quality settings
- Processing time is proportional to clip length

## Performance Tips

1. **Download only what you need**: Specify precise time ranges to minimize download size
2. **Chain operations efficiently**: Use the complete workflow to avoid re-encoding
3. **Use appropriate quality**: Don't use higher quality than needed for your use case
4. **Batch similar operations**: Process multiple clips with similar settings together

## Next Steps

After trying these examples:
- Check out the main modules for more advanced usage
- Use the CLI for quick command-line operations
- Build your own custom workflows combining different operations
