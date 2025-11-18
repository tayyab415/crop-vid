"""
Example: Download multiple segments from the same video.

This is more efficient than downloading each segment separately,
as it extracts video info only once.
"""

from video_downloader import download_multiple_segments

# Example YouTube URL
VIDEO_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

# Define multiple time ranges to download
# Format: [(start1, end1), (start2, end2), ...]
time_ranges = [
    (10, 25),    # First clip: 10-25 seconds
    (45, 60),    # Second clip: 45-60 seconds
    (90, 105),   # Third clip: 90-105 seconds
]

print(f"Downloading {len(time_ranges)} segments from video...")
output_files = download_multiple_segments(
    url=VIDEO_URL,
    time_ranges=time_ranges,
    output_pattern='segment'
)

print(f"\n✓ Downloaded {len(output_files)} files:")
for i, file in enumerate(output_files, 1):
    print(f"  {i}. {file}")

# Now you can concatenate them if needed
from post_processor import concatenate_clips

print("\nConcatenating all segments into one video...")
final_output = concatenate_clips(output_files, 'combined_segments.mp4')
print(f"✓ Combined video saved: {final_output}")
