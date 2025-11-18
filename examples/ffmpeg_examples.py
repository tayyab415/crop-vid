"""
Example: Using ffmpeg-python for advanced editing.

This shows how to use lower-level ffmpeg operations for more control.
"""

from video_downloader import download_video_segment
from post_processor import (
    crop_with_ffmpeg,
    add_watermark,
    convert_format,
    extract_audio,
    get_video_dimensions
)

# Example YouTube URL
VIDEO_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

# First, download a segment
print("Downloading video segment...")
video_file = download_video_segment(VIDEO_URL, 45, 60, 'source_clip')

# Get video dimensions
print("\nGetting video dimensions...")
width, height = get_video_dimensions(video_file)
print(f"Video size: {width}x{height}")

# Example 1: Fast cropping with ffmpeg
print("\nExample 1: Fast crop with ffmpeg...")
crop_with_ffmpeg(
    input_file=video_file,
    output_file='ffmpeg_cropped.mp4',
    width=640,
    height=480,
    x=100,
    y=100
)

# Example 2: Extract audio
print("\nExample 2: Extract audio...")
extract_audio(
    video_file=video_file,
    output_file='extracted_audio.mp3'
)

# Example 3: Convert format with custom quality
print("\nExample 3: Convert to high quality H.264...")
convert_format(
    input_file=video_file,
    output_file='high_quality.mp4',
    video_codec='libx264',
    audio_codec='aac',
    crf=18  # Lower CRF = higher quality (18 is near-lossless)
)

# Example 4: Add watermark (if you have a watermark image)
# Uncomment if you have a watermark.png file
"""
print("\nExample 4: Add watermark...")
add_watermark(
    video_file=video_file,
    watermark_file='watermark.png',
    output_file='watermarked.mp4',
    x=10,   # Watermark position
    y=10
)
"""

print("\n✓ FFmpeg examples complete!")
print("\nNote: FFmpeg operations are generally faster than MoviePy")
print("for simple tasks like cropping and format conversion.")
