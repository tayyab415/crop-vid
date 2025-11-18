"""
Complete workflow for downloading and processing YouTube video segments.

This module combines the download and post-processing steps into a single
convenient workflow.
"""

import os
from typing import Optional, Tuple
from video_downloader import download_video_segment, validate_time_range
from post_processor import crop_video, resize_video, add_fade, change_speed


def process_youtube_clip(
    url: str,
    start: float,
    end: float,
    crop_coords: Optional[Tuple[int, int, int, int]] = None,
    resize_to: Optional[Tuple[int, int]] = None,
    fade_in: float = 0,
    fade_out: float = 0,
    speed: float = 1.0,
    output: str = 'final.mp4',
    keep_temp: bool = False
) -> str:
    """
    Complete workflow: Download YouTube segment and apply post-processing.
    
    This function handles the entire pipeline from download to final output,
    including cleanup of temporary files.
    
    Args:
        url: YouTube video URL
        start: Start time in seconds
        end: End time in seconds
        crop_coords: Optional tuple (x1, y1, x2, y2) for cropping
        resize_to: Optional tuple (width, height) for resizing
        fade_in: Fade in duration in seconds (default: 0)
        fade_out: Fade out duration in seconds (default: 0)
        speed: Speed multiplier (default: 1.0)
        output: Final output filename (default: 'final.mp4')
        keep_temp: Keep temporary files (default: False)
    
    Returns:
        str: Path to the final output file
        
    Example:
        >>> process_youtube_clip(
        ...     url='https://www.youtube.com/watch?v=VIDEO_ID',
        ...     start=45,
        ...     end=60,
        ...     crop_coords=(100, 100, 500, 400),
        ...     fade_in=0.5,
        ...     fade_out=0.5,
        ...     output='my_clip.mp4'
        ... )
        'my_clip.mp4'
    """
    temp_files = []
    current_file = None
    
    try:
        # Validate time range
        print("Validating time range...")
        if not validate_time_range(start, end, url):
            raise ValueError("Invalid time range")
        
        # Step 1: Download the segment
        print(f"\n[1/5] Downloading segment ({start}s to {end}s)...")
        temp_download = 'temp_download'
        current_file = download_video_segment(url, start, end, temp_download)
        temp_files.append(current_file)
        
        # Step 2: Apply crop if specified
        if crop_coords:
            print(f"\n[2/5] Cropping video...")
            x1, y1, x2, y2 = crop_coords
            temp_crop = 'temp_cropped.mp4'
            current_file = crop_video(current_file, temp_crop, x1, y1, x2, y2)
            temp_files.append(temp_crop)
        else:
            print("\n[2/5] Skipping crop (not specified)")
        
        # Step 3: Apply resize if specified
        if resize_to:
            print(f"\n[3/5] Resizing video...")
            width, height = resize_to
            temp_resize = 'temp_resized.mp4'
            current_file = resize_video(current_file, temp_resize, width, height)
            temp_files.append(temp_resize)
        else:
            print("\n[3/5] Skipping resize (not specified)")
        
        # Step 4: Apply speed change if specified
        if speed != 1.0:
            print(f"\n[4/5] Changing speed to {speed}x...")
            temp_speed = 'temp_speed.mp4'
            current_file = change_speed(current_file, temp_speed, speed)
            temp_files.append(temp_speed)
        else:
            print("\n[4/5] Skipping speed change (1.0x)")
        
        # Step 5: Apply fade effects if specified
        if fade_in > 0 or fade_out > 0:
            print(f"\n[5/5] Adding fade effects...")
            temp_fade = 'temp_fade.mp4'
            current_file = add_fade(current_file, temp_fade, fade_in, fade_out)
            temp_files.append(temp_fade)
        else:
            print("\n[5/5] Skipping fade effects (not specified)")
        
        # Final step: Move to output location
        if current_file != output:
            print(f"\nFinalizing output: {output}")
            if os.path.exists(output):
                os.remove(output)
            os.rename(current_file, output)
            # Remove from temp_files since we renamed it
            if current_file in temp_files:
                temp_files.remove(current_file)
        
        print(f"\n✓ Processing complete! Output: {output}")
        return output
        
    except Exception as e:
        print(f"\n✗ Processing failed: {e}")
        raise
        
    finally:
        # Cleanup temporary files unless keep_temp is True
        if not keep_temp and temp_files:
            print("\nCleaning up temporary files...")
            for temp_file in temp_files:
                try:
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
                        print(f"  Removed: {temp_file}")
                except Exception as e:
                    print(f"  Warning: Could not remove {temp_file}: {e}")


def simple_download(
    url: str,
    start: float,
    end: float,
    output: str = 'clip.mp4'
) -> str:
    """
    Simple wrapper for downloading a video segment without post-processing.
    
    Args:
        url: YouTube video URL
        start: Start time in seconds
        end: End time in seconds
        output: Output filename (default: 'clip.mp4')
    
    Returns:
        str: Path to the downloaded file
    """
    print(f"Downloading segment from {start}s to {end}s...")
    
    # Validate time range
    if not validate_time_range(start, end, url):
        raise ValueError("Invalid time range")
    
    # Download directly to output filename
    output_base = output.rsplit('.', 1)[0]  # Remove extension
    result = download_video_segment(url, start, end, output_base)
    
    # Rename if extension differs
    if result != output:
        if os.path.exists(output):
            os.remove(output)
        os.rename(result, output)
        result = output
    
    print(f"✓ Download complete: {result}")
    return result


def download_and_crop(
    url: str,
    start: float,
    end: float,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    output: str = 'cropped.mp4'
) -> str:
    """
    Convenience function for downloading and cropping in one step.
    
    Args:
        url: YouTube video URL
        start: Start time in seconds
        end: End time in seconds
        x1: Left coordinate of crop rectangle
        y1: Top coordinate of crop rectangle
        x2: Right coordinate of crop rectangle
        y2: Bottom coordinate of crop rectangle
        output: Output filename (default: 'cropped.mp4')
    
    Returns:
        str: Path to the final cropped file
    """
    return process_youtube_clip(
        url=url,
        start=start,
        end=end,
        crop_coords=(x1, y1, x2, y2),
        output=output
    )


def download_and_resize(
    url: str,
    start: float,
    end: float,
    width: int,
    height: int,
    output: str = 'resized.mp4'
) -> str:
    """
    Convenience function for downloading and resizing in one step.
    
    Args:
        url: YouTube video URL
        start: Start time in seconds
        end: End time in seconds
        width: Target width in pixels
        height: Target height in pixels
        output: Output filename (default: 'resized.mp4')
    
    Returns:
        str: Path to the final resized file
    """
    return process_youtube_clip(
        url=url,
        start=start,
        end=end,
        resize_to=(width, height),
        output=output
    )


if __name__ == '__main__':
    print("YouTube Video Processing Workflow")
    print("=" * 50)
    print("\nThis module provides complete workflows for downloading")
    print("and processing YouTube video segments.")
    print("\nMain functions:")
    print("  - process_youtube_clip() - Full pipeline with all options")
    print("  - simple_download() - Just download, no processing")
    print("  - download_and_crop() - Download + crop")
    print("  - download_and_resize() - Download + resize")
    print("\nExample usage:")
    print("  from workflow import process_youtube_clip")
    print("  process_youtube_clip(")
    print("      url='https://www.youtube.com/watch?v=VIDEO_ID',")
    print("      start=45, end=60,")
    print("      crop_coords=(100, 100, 500, 400),")
    print("      output='my_clip.mp4'")
    print("  )")
