"""
Core video segment downloader using yt-dlp.

This module provides efficient downloading of specific time segments from YouTube videos
without downloading the entire video file.
"""

import yt_dlp
import os
from typing import List, Tuple, Optional


def download_video_segment(
    url: str,
    start_time: float,
    end_time: float,
    output_filename: str = 'clip',
    format_spec: str = 'best'
) -> str:
    """
    Download only a specific time range from a YouTube video.
    
    This downloads ONLY the specified segment, not the entire video,
    resulting in much faster downloads and smaller file sizes.
    
    Args:
        url: YouTube video URL
        start_time: Start time in seconds (int or float)
        end_time: End time in seconds (int or float)
        output_filename: Output filename without extension (default: 'clip')
        format_spec: Format specification for yt-dlp (default: 'best')
                    Options:
                    - 'best': Best single-file format
                    - 'bestvideo+bestaudio': Separate streams merged
                    - 'bestvideo[height<=720]+bestaudio': Limit resolution
    
    Returns:
        str: Path to the downloaded file
        
    Raises:
        yt_dlp.utils.DownloadError: If download fails
        Exception: For other unexpected errors
        
    Example:
        >>> download_video_segment(
        ...     'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
        ...     45, 60, 'my_clip'
        ... )
        'my_clip.mp4'
    """
    ydl_opts = {
        'format': format_spec,
        'download_ranges': yt_dlp.utils.download_range_func(None, [(start_time, end_time)]),
        'outtmpl': f'{output_filename}.%(ext)s',
        'force_keyframes_at_cuts': True,  # Critical for accurate cuts
        'quiet': False,
        'no_warnings': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            ext = info.get('ext', 'mp4')
            output_path = f"{output_filename}.{ext}"
            print(f"✓ Downloaded segment: {output_path}")
            return output_path
    except yt_dlp.utils.DownloadError as e:
        print(f"✗ Download failed: {e}")
        raise
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        raise


def download_multiple_segments(
    url: str,
    time_ranges: List[Tuple[float, float]],
    output_pattern: str = 'clip',
    format_spec: str = 'best'
) -> List[str]:
    """
    Download multiple time ranges from the same video.
    
    This is more efficient than calling download_video_segment multiple times
    for the same video, as it extracts video info only once.
    
    Args:
        url: YouTube video URL
        time_ranges: List of tuples [(start1, end1), (start2, end2), ...]
        output_pattern: Output filename pattern (will add numbers)
        format_spec: Format specification for yt-dlp
    
    Returns:
        List[str]: Paths to all downloaded files
        
    Example:
        >>> download_multiple_segments(
        ...     'https://www.youtube.com/watch?v=VIDEO_ID',
        ...     [(10, 25), (45, 60), (90, 105)],
        ...     'clip'
        ... )
        ['clip_001.mp4', 'clip_002.mp4', 'clip_003.mp4']
    """
    ydl_opts = {
        'format': format_spec,
        'download_ranges': yt_dlp.utils.download_range_func(None, time_ranges),
        'outtmpl': f'{output_pattern}_%(autonumber)s.%(ext)s',
        'force_keyframes_at_cuts': True,
        'quiet': False,
        'no_warnings': False,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            ext = info.get('ext', 'mp4')
            
            # Generate expected output filenames
            output_files = [
                f"{output_pattern}_{i+1:03d}.{ext}" 
                for i in range(len(time_ranges))
            ]
            
            print(f"✓ Downloaded {len(time_ranges)} segments")
            return output_files
    except yt_dlp.utils.DownloadError as e:
        print(f"✗ Download failed: {e}")
        raise
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        raise


def download_video_segment_custom(
    url: str,
    start_time: float,
    end_time: float,
    output_filename: str = 'clip',
    **ydl_opts_override
) -> str:
    """
    Download a video segment with custom yt-dlp options.
    
    This provides full control over yt-dlp options for advanced users.
    
    Args:
        url: YouTube video URL
        start_time: Start time in seconds
        end_time: End time in seconds
        output_filename: Output filename without extension
        **ydl_opts_override: Additional yt-dlp options to override defaults
    
    Returns:
        str: Path to the downloaded file
        
    Example:
        >>> download_video_segment_custom(
        ...     'https://www.youtube.com/watch?v=VIDEO_ID',
        ...     45, 60, 'clip',
        ...     format='bestvideo[height<=720]+bestaudio',
        ...     postprocessors=[{
        ...         'key': 'FFmpegVideoConvertor',
        ...         'preferedformat': 'mp4',
        ...     }]
        ... )
    """
    default_opts = {
        'format': 'best',
        'download_ranges': yt_dlp.utils.download_range_func(None, [(start_time, end_time)]),
        'outtmpl': f'{output_filename}.%(ext)s',
        'force_keyframes_at_cuts': True,
        'quiet': False,
        'no_warnings': False,
    }
    
    # Merge custom options
    ydl_opts = {**default_opts, **ydl_opts_override}
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            ext = info.get('ext', 'mp4')
            output_path = f"{output_filename}.{ext}"
            print(f"✓ Downloaded segment: {output_path}")
            return output_path
    except Exception as e:
        print(f"✗ Download failed: {e}")
        raise


def get_video_info(url: str) -> dict:
    """
    Get video information without downloading.
    
    Useful for checking video duration, available formats, etc.
    
    Args:
        url: YouTube video URL
    
    Returns:
        dict: Video information dictionary
        
    Example:
        >>> info = get_video_info('https://www.youtube.com/watch?v=VIDEO_ID')
        >>> print(f"Duration: {info['duration']} seconds")
        >>> print(f"Title: {info['title']}")
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title'),
                'duration': info.get('duration'),
                'uploader': info.get('uploader'),
                'upload_date': info.get('upload_date'),
                'view_count': info.get('view_count'),
                'formats': info.get('formats', []),
                'thumbnail': info.get('thumbnail'),
            }
    except Exception as e:
        print(f"✗ Failed to get video info: {e}")
        raise


def validate_time_range(start_time: float, end_time: float, url: str) -> bool:
    """
    Validate that the time range is valid for the given video.
    
    Args:
        start_time: Start time in seconds
        end_time: End time in seconds
        url: YouTube video URL
    
    Returns:
        bool: True if valid, False otherwise
    """
    if start_time < 0:
        print("✗ Start time cannot be negative")
        return False
    
    if end_time <= start_time:
        print("✗ End time must be greater than start time")
        return False
    
    try:
        info = get_video_info(url)
        duration = info.get('duration')
        
        if duration and end_time > duration:
            print(f"✗ End time ({end_time}s) exceeds video duration ({duration}s)")
            return False
        
        return True
    except Exception as e:
        print(f"⚠ Could not validate time range: {e}")
        return True  # Allow download to proceed


if __name__ == '__main__':
    # Example usage
    print("Example: Downloading a 15-second clip")
    print("-" * 50)
    
    # Note: Replace with a real URL for testing
    example_url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
    
    try:
        # Get video info first
        print("Getting video info...")
        info = get_video_info(example_url)
        print(f"Title: {info['title']}")
        print(f"Duration: {info['duration']} seconds")
        
        # Download a segment
        print("\nDownloading segment (45s to 60s)...")
        output = download_video_segment(example_url, 45, 60, 'test_clip')
        print(f"Saved to: {output}")
        
    except Exception as e:
        print(f"Example failed: {e}")
