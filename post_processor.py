"""
Post-processing utilities for video editing using MoviePy and ffmpeg-python.

This module provides functions for cropping, resizing, concatenating, and other
video editing operations after downloading segments.
"""

# MoviePy 2.x uses direct imports, not .editor submodule
from moviepy import VideoFileClip, concatenate_videoclips, CompositeVideoClip
import ffmpeg
import os
from typing import List, Optional, Tuple


# ============================================================================
# MoviePy-based functions (Higher-level, easier to use)
# ============================================================================

def crop_video(
    input_file: str,
    output_file: str,
    x1: int,
    y1: int,
    x2: int,
    y2: int
) -> str:
    """
    Crop video to specified rectangle using MoviePy.
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        x1: Left coordinate of crop rectangle
        y1: Top coordinate of crop rectangle
        x2: Right coordinate of crop rectangle
        y2: Bottom coordinate of crop rectangle
    
    Returns:
        str: Path to the output file
        
    Example:
        >>> crop_video('input.mp4', 'output.mp4', 100, 100, 500, 400)
        'output.mp4'
    """
    try:
        print(f"Cropping video: {input_file}")
        clip = VideoFileClip(input_file)
        
        # MoviePy 2.x uses cropped() method instead of crop()
        width = x2 - x1
        height = y2 - y1
        cropped = clip.cropped(x1=x1, y1=y1, width=width, height=height)
        
        cropped.write_videofile(output_file, codec='libx264', audio_codec='aac')
        clip.close()
        cropped.close()
        print(f"✓ Cropped video saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Crop failed: {e}")
        raise


def crop_to_aspect_ratio(
    input_file: str,
    output_file: str,
    aspect_ratio: str = '16:9',
    position: str = 'center'
) -> str:
    """
    Crop video to specific aspect ratio (smart crop for social media).
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        aspect_ratio: Target aspect ratio ('16:9', '9:16', '1:1', '4:5', '4:3')
        position: Crop position ('center', 'top', 'bottom', 'left', 'right')
    
    Returns:
        str: Path to the output file
        
    Example:
        >>> crop_to_aspect_ratio('input.mp4', 'output.mp4', '9:16', 'center')
        'output.mp4'
    """
    try:
        print(f"Cropping to {aspect_ratio} aspect ratio...")
        clip = VideoFileClip(input_file)
        
        # Get original dimensions
        original_width = clip.w
        original_height = clip.h
        
        # Parse target aspect ratio
        aspect_ratios = {
            '16:9': 16/9,    # Landscape (YouTube, TV)
            '9:16': 9/16,    # Vertical (TikTok, Instagram Reels, YouTube Shorts)
            '1:1': 1/1,      # Square (Instagram feed)
            '4:5': 4/5,      # Portrait (Instagram feed)
            '4:3': 4/3,      # Classic (Old TV)
        }
        
        if aspect_ratio not in aspect_ratios:
            raise ValueError(f"Invalid aspect ratio. Choose from: {list(aspect_ratios.keys())}")
        
        target_ratio = aspect_ratios[aspect_ratio]
        original_ratio = original_width / original_height
        
        # Calculate crop dimensions
        if original_ratio > target_ratio:
            # Video is wider than target, crop width
            new_width = int(original_height * target_ratio)
            new_height = original_height
        else:
            # Video is taller than target, crop height
            new_width = original_width
            new_height = int(original_width / target_ratio)
        
        # Calculate crop position
        if position == 'center':
            x1 = (original_width - new_width) // 2
            y1 = (original_height - new_height) // 2
        elif position == 'top':
            x1 = (original_width - new_width) // 2
            y1 = 0
        elif position == 'bottom':
            x1 = (original_width - new_width) // 2
            y1 = original_height - new_height
        elif position == 'left':
            x1 = 0
            y1 = (original_height - new_height) // 2
        elif position == 'right':
            x1 = original_width - new_width
            y1 = (original_height - new_height) // 2
        else:
            x1 = (original_width - new_width) // 2
            y1 = (original_height - new_height) // 2
        
        # Crop using MoviePy 2.x API
        cropped = clip.cropped(x1=x1, y1=y1, width=new_width, height=new_height)
        
        print(f"  Original: {original_width}x{original_height}")
        print(f"  Cropped: {new_width}x{new_height} at ({x1}, {y1})")
        
        cropped.write_videofile(output_file, codec='libx264', audio_codec='aac')
        clip.close()
        cropped.close()
        
        print(f"✓ Cropped to {aspect_ratio} saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Aspect ratio crop failed: {e}")
        raise


def resize_video(
    input_file: str,
    output_file: str,
    width: int,
    height: int
) -> str:
    """
    Resize video to specific dimensions using MoviePy.
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        width: Target width in pixels
        height: Target height in pixels
    
    Returns:
        str: Path to the output file
        
    Example:
        >>> resize_video('input.mp4', 'output.mp4', 1280, 720)
        'output.mp4'
    """
    try:
        print(f"Resizing video: {input_file} to {width}x{height}")
        clip = VideoFileClip(input_file)
        resized = clip.resize((width, height))
        resized.write_videofile(output_file, codec='libx264', audio_codec='aac')
        clip.close()
        resized.close()
        print(f"✓ Resized video saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Resize failed: {e}")
        raise


def concatenate_clips(
    input_files: List[str],
    output_file: str,
    method: str = 'compose'
) -> str:
    """
    Join multiple video clips together using MoviePy.
    
    Args:
        input_files: List of input video file paths
        output_file: Output video file path
        method: Concatenation method ('compose' or 'chain')
                - 'compose': All clips must have same size and fps
                - 'chain': More flexible but slower
    
    Returns:
        str: Path to the output file
        
    Example:
        >>> concatenate_clips(['clip1.mp4', 'clip2.mp4'], 'final.mp4')
        'final.mp4'
    """
    try:
        print(f"Concatenating {len(input_files)} clips...")
        clips = [VideoFileClip(f) for f in input_files]
        final = concatenate_videoclips(clips, method=method)
        final.write_videofile(output_file, codec='libx264', audio_codec='aac')
        
        # Clean up
        for clip in clips:
            clip.close()
        final.close()
        
        print(f"✓ Concatenated video saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Concatenation failed: {e}")
        raise


def add_fade(
    input_file: str,
    output_file: str,
    fade_in_duration: float = 0,
    fade_out_duration: float = 0
) -> str:
    """
    Add fade in/out effects to video using MoviePy.
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        fade_in_duration: Fade in duration in seconds (0 = no fade in)
        fade_out_duration: Fade out duration in seconds (0 = no fade out)
    
    Returns:
        str: Path to the output file
    """
    try:
        print(f"Adding fade effects to: {input_file}")
        clip = VideoFileClip(input_file)
        
        if fade_in_duration > 0:
            clip = clip.fadein(fade_in_duration)
        if fade_out_duration > 0:
            clip = clip.fadeout(fade_out_duration)
        
        clip.write_videofile(output_file, codec='libx264', audio_codec='aac')
        clip.close()
        
        print(f"✓ Video with fades saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Fade effect failed: {e}")
        raise


def change_speed(
    input_file: str,
    output_file: str,
    speed_factor: float
) -> str:
    """
    Change video playback speed using MoviePy.
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        speed_factor: Speed multiplier (2.0 = 2x speed, 0.5 = half speed)
    
    Returns:
        str: Path to the output file
        
    Example:
        >>> change_speed('input.mp4', 'output.mp4', 2.0)  # 2x speed
        'output.mp4'
    """
    try:
        print(f"Changing speed by {speed_factor}x: {input_file}")
        clip = VideoFileClip(input_file)
        sped_up = clip.speedx(speed_factor)
        sped_up.write_videofile(output_file, codec='libx264', audio_codec='aac')
        clip.close()
        sped_up.close()
        print(f"✓ Speed-adjusted video saved: {output_file}")
        return output_file
    except Exception as e:
        print(f"✗ Speed change failed: {e}")
        raise


# ============================================================================
# ffmpeg-python based functions (Lower-level, more control)
# ============================================================================

def crop_with_ffmpeg(
    input_file: str,
    output_file: str,
    width: int,
    height: int,
    x: int = 0,
    y: int = 0
) -> str:
    """
    Crop video using ffmpeg directly (faster than MoviePy).
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        width: Width of crop rectangle
        height: Height of crop rectangle
        x: X offset of crop rectangle (default: 0)
        y: Y offset of crop rectangle (default: 0)
    
    Returns:
        str: Path to the output file
    """
    try:
        print(f"Cropping with ffmpeg: {input_file}")
        stream = ffmpeg.input(input_file)
        stream = ffmpeg.crop(stream, x, y, width, height)
        stream = ffmpeg.output(stream, output_file, vcodec='libx264', acodec='aac')
        ffmpeg.run(stream, overwrite_output=True, quiet=True)
        print(f"✓ Cropped video saved: {output_file}")
        return output_file
    except ffmpeg.Error as e:
        print(f"✗ FFmpeg crop failed: {e.stderr.decode() if e.stderr else e}")
        raise
    except Exception as e:
        print(f"✗ Crop failed: {e}")
        raise


def add_watermark(
    video_file: str,
    watermark_file: str,
    output_file: str,
    x: int = 10,
    y: int = 10
) -> str:
    """
    Overlay watermark image on video using ffmpeg.
    
    Args:
        video_file: Input video file path
        watermark_file: Watermark image file path (PNG recommended)
        output_file: Output video file path
        x: X position of watermark (default: 10)
        y: Y position of watermark (default: 10)
    
    Returns:
        str: Path to the output file
    """
    try:
        print(f"Adding watermark to: {video_file}")
        video = ffmpeg.input(video_file)
        watermark = ffmpeg.input(watermark_file)
        
        (
            ffmpeg
            .overlay(video, watermark, x=x, y=y)
            .output(output_file, vcodec='libx264', acodec='copy')
            .run(overwrite_output=True, quiet=True)
        )
        
        print(f"✓ Video with watermark saved: {output_file}")
        return output_file
    except ffmpeg.Error as e:
        print(f"✗ FFmpeg watermark failed: {e.stderr.decode() if e.stderr else e}")
        raise
    except Exception as e:
        print(f"✗ Watermark failed: {e}")
        raise


def convert_format(
    input_file: str,
    output_file: str,
    video_codec: str = 'libx264',
    audio_codec: str = 'aac',
    crf: int = 23
) -> str:
    """
    Convert video to different format/codec using ffmpeg.
    
    Args:
        input_file: Input video file path
        output_file: Output video file path
        video_codec: Video codec (default: 'libx264')
        audio_codec: Audio codec (default: 'aac')
        crf: Constant Rate Factor for quality (0-51, lower = better, default: 23)
    
    Returns:
        str: Path to the output file
    """
    try:
        print(f"Converting format: {input_file}")
        (
            ffmpeg
            .input(input_file)
            .output(output_file, vcodec=video_codec, acodec=audio_codec, crf=crf)
            .run(overwrite_output=True, quiet=True)
        )
        print(f"✓ Converted video saved: {output_file}")
        return output_file
    except ffmpeg.Error as e:
        print(f"✗ FFmpeg conversion failed: {e.stderr.decode() if e.stderr else e}")
        raise
    except Exception as e:
        print(f"✗ Conversion failed: {e}")
        raise


def get_video_dimensions(video_file: str) -> Tuple[int, int]:
    """
    Get video width and height using ffmpeg.
    
    Args:
        video_file: Video file path
    
    Returns:
        Tuple[int, int]: (width, height)
    """
    try:
        probe = ffmpeg.probe(video_file)
        video_stream = next(
            (stream for stream in probe['streams'] if stream['codec_type'] == 'video'),
            None
        )
        if video_stream:
            width = int(video_stream['width'])
            height = int(video_stream['height'])
            return (width, height)
        else:
            raise ValueError("No video stream found")
    except Exception as e:
        print(f"✗ Failed to get dimensions: {e}")
        raise


def extract_audio(
    video_file: str,
    output_file: str,
    audio_codec: str = 'mp3'
) -> str:
    """
    Extract audio from video using ffmpeg.
    
    Args:
        video_file: Input video file path
        output_file: Output audio file path
        audio_codec: Audio codec/format (default: 'mp3')
    
    Returns:
        str: Path to the output audio file
    """
    try:
        print(f"Extracting audio from: {video_file}")
        (
            ffmpeg
            .input(video_file)
            .output(output_file, acodec=audio_codec, vn=None)
            .run(overwrite_output=True, quiet=True)
        )
        print(f"✓ Audio extracted: {output_file}")
        return output_file
    except ffmpeg.Error as e:
        print(f"✗ FFmpeg audio extraction failed: {e.stderr.decode() if e.stderr else e}")
        raise
    except Exception as e:
        print(f"✗ Audio extraction failed: {e}")
        raise


if __name__ == '__main__':
    print("Post-processing utilities module")
    print("Import this module to use video editing functions")
    print("\nAvailable functions:")
    print("  - crop_video() - Crop video to rectangle")
    print("  - resize_video() - Resize video dimensions")
    print("  - concatenate_clips() - Join multiple videos")
    print("  - add_fade() - Add fade in/out effects")
    print("  - change_speed() - Change playback speed")
    print("  - crop_with_ffmpeg() - Fast cropping with ffmpeg")
    print("  - add_watermark() - Add watermark overlay")
    print("  - convert_format() - Convert video format/codec")
    print("  - get_video_dimensions() - Get video size")
    print("  - extract_audio() - Extract audio from video")
