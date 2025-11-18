"""
Example: Creating a highlight reel from multiple video clips.

This demonstrates downloading multiple segments from different videos
and combining them into a single highlight reel.
"""

from video_downloader import download_video_segment
from post_processor import concatenate_clips, add_fade
import os

# Define your highlight clips
# Each entry: (url, start_time, end_time, description)
highlights = [
    ('https://www.youtube.com/watch?v=VIDEO_ID_1', 30, 45, 'First highlight'),
    ('https://www.youtube.com/watch?v=VIDEO_ID_2', 120, 135, 'Second highlight'),
    ('https://www.youtube.com/watch?v=VIDEO_ID_3', 60, 75, 'Third highlight'),
]

downloaded_clips = []

print("Downloading all highlight clips...")
print("=" * 60)

for i, (url, start, end, description) in enumerate(highlights, 1):
    print(f"\n[{i}/{len(highlights)}] Downloading: {description}")
    print(f"  Time range: {start}s to {end}s")
    
    try:
        output_file = download_video_segment(
            url=url,
            start_time=start,
            end_time=end,
            output_filename=f'highlight_{i:02d}'
        )
        downloaded_clips.append(output_file)
        print(f"  ✓ Downloaded: {output_file}")
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        continue

if not downloaded_clips:
    print("\n✗ No clips were downloaded successfully")
    exit(1)

# Add fade transitions to each clip
print("\n\nAdding fade transitions to clips...")
print("=" * 60)

faded_clips = []
for i, clip in enumerate(downloaded_clips, 1):
    print(f"Processing clip {i}/{len(downloaded_clips)}...")
    faded_file = f'faded_{i:02d}.mp4'
    add_fade(clip, faded_file, fade_in=0.5, fade_out=0.5)
    faded_clips.append(faded_file)

# Concatenate all clips into final highlight reel
print("\n\nCreating final highlight reel...")
print("=" * 60)

final_output = 'highlight_reel.mp4'
concatenate_clips(faded_clips, final_output)

# Cleanup temporary files
print("\nCleaning up temporary files...")
for clip in downloaded_clips + faded_clips:
    try:
        if os.path.exists(clip) and clip != final_output:
            os.remove(clip)
            print(f"  Removed: {clip}")
    except Exception as e:
        print(f"  Warning: Could not remove {clip}: {e}")

print("\n" + "=" * 60)
print(f"✓ SUCCESS! Highlight reel created: {final_output}")
print(f"Total clips combined: {len(downloaded_clips)}")
print("=" * 60)
