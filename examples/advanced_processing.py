"""
Example: Advanced processing with crop, resize, and effects.

This demonstrates the full workflow with all post-processing options.
"""

from workflow import process_youtube_clip

# Example YouTube URL
VIDEO_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

print("Example 1: Download and Crop")
print("=" * 60)
process_youtube_clip(
    url=VIDEO_URL,
    start=45,
    end=60,
    crop_coords=(100, 100, 500, 400),  # (x1, y1, x2, y2)
    output='example1_cropped.mp4'
)

print("\n\nExample 2: Download and Resize to 720p")
print("=" * 60)
process_youtube_clip(
    url=VIDEO_URL,
    start=45,
    end=60,
    resize_to=(1280, 720),  # (width, height)
    output='example2_resized.mp4'
)

print("\n\nExample 3: Download with Fade Effects")
print("=" * 60)
process_youtube_clip(
    url=VIDEO_URL,
    start=45,
    end=60,
    fade_in=0.5,   # 0.5 second fade in
    fade_out=0.5,  # 0.5 second fade out
    output='example3_faded.mp4'
)

print("\n\nExample 4: Download at 2x Speed")
print("=" * 60)
process_youtube_clip(
    url=VIDEO_URL,
    start=45,
    end=60,
    speed=2.0,  # 2x playback speed
    output='example4_fast.mp4'
)

print("\n\nExample 5: Complete Workflow (All Options)")
print("=" * 60)
process_youtube_clip(
    url=VIDEO_URL,
    start=45,
    end=60,
    crop_coords=(100, 50, 600, 450),  # Crop to specific area
    resize_to=(640, 360),              # Resize to 360p
    fade_in=0.5,                       # Add fade in
    fade_out=0.5,                      # Add fade out
    speed=1.5,                         # 1.5x speed
    output='example5_complete.mp4',
    keep_temp=False                    # Clean up temp files
)

print("\n\n✓ All examples complete!")
