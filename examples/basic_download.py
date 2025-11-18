"""
Basic example: Download a single video segment without post-processing.

This is the simplest use case - just download a specific time range
from a YouTube video.
"""

from video_downloader import download_video_segment, get_video_info

# Example YouTube URL (replace with your own)
VIDEO_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

# Get video info first (optional but recommended)
print("Fetching video information...")
info = get_video_info(VIDEO_URL)
print(f"Title: {info['title']}")
print(f"Duration: {info['duration']} seconds")
print(f"Uploader: {info['uploader']}")

# Download a 15-second clip (from 45s to 60s)
print("\nDownloading segment...")
output_file = download_video_segment(
    url=VIDEO_URL,
    start_time=45,
    end_time=60,
    output_filename='basic_clip'
)

print(f"\n✓ Done! Saved to: {output_file}")
print(f"File size: ~1-2MB (instead of downloading entire video)")
