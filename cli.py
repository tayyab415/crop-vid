#!/usr/bin/env python3
"""
Command-line interface for YouTube video trimming and editing.

This CLI provides easy access to all functionality for downloading and
processing YouTube video segments.
"""

import argparse
import sys
from workflow import process_youtube_clip, simple_download
from video_downloader import download_multiple_segments, get_video_info


def main():
    parser = argparse.ArgumentParser(
        description='Download and edit specific segments from YouTube videos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Simple download of 15-second clip
  %(prog)s https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 -o clip.mp4

  # Download and crop
  %(prog)s https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 \\
    --crop 100 100 500 400 -o cropped.mp4

  # Download with fade effects
  %(prog)s https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 \\
    --fade-in 0.5 --fade-out 0.5 -o faded.mp4

  # Download multiple segments
  %(prog)s https://youtube.com/watch?v=VIDEO_ID \\
    --segments 10 25 45 60 90 105

  # Get video info
  %(prog)s https://youtube.com/watch?v=VIDEO_ID --info

  # Complete workflow with all options
  %(prog)s https://youtube.com/watch?v=VIDEO_ID --start 45 --end 60 \\
    --crop 100 100 500 400 --resize 1280 720 \\
    --fade-in 0.5 --fade-out 0.5 --speed 1.5 \\
    -o final.mp4
        '''
    )
    
    # Required arguments
    parser.add_argument(
        'url',
        help='YouTube video URL'
    )
    
    # Time range arguments
    time_group = parser.add_argument_group('Time range')
    time_group.add_argument(
        '--start', '-s',
        type=float,
        help='Start time in seconds'
    )
    time_group.add_argument(
        '--end', '-e',
        type=float,
        help='End time in seconds'
    )
    time_group.add_argument(
        '--segments',
        nargs='+',
        type=float,
        metavar='TIME',
        help='Multiple time points for segments (pairs: start1 end1 start2 end2 ...)'
    )
    
    # Output arguments
    parser.add_argument(
        '--output', '-o',
        default='output.mp4',
        help='Output filename (default: output.mp4)'
    )
    
    # Post-processing arguments
    edit_group = parser.add_argument_group('Post-processing options')
    edit_group.add_argument(
        '--crop',
        nargs=4,
        type=int,
        metavar=('X1', 'Y1', 'X2', 'Y2'),
        help='Crop coordinates (x1 y1 x2 y2)'
    )
    edit_group.add_argument(
        '--resize',
        nargs=2,
        type=int,
        metavar=('WIDTH', 'HEIGHT'),
        help='Resize dimensions (width height)'
    )
    edit_group.add_argument(
        '--fade-in',
        type=float,
        default=0,
        metavar='DURATION',
        help='Fade in duration in seconds (default: 0)'
    )
    edit_group.add_argument(
        '--fade-out',
        type=float,
        default=0,
        metavar='DURATION',
        help='Fade out duration in seconds (default: 0)'
    )
    edit_group.add_argument(
        '--speed',
        type=float,
        default=1.0,
        metavar='FACTOR',
        help='Speed multiplier (default: 1.0, 2.0 = 2x speed)'
    )
    
    # Other options
    parser.add_argument(
        '--keep-temp',
        action='store_true',
        help='Keep temporary files after processing'
    )
    parser.add_argument(
        '--info',
        action='store_true',
        help='Show video information and exit'
    )
    parser.add_argument(
        '--format',
        default='best',
        help='Video format (default: best). See yt-dlp format selection.'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.info:
        # Show video info and exit
        print("Fetching video information...")
        try:
            info = get_video_info(args.url)
            print("\n" + "=" * 60)
            print(f"Title: {info['title']}")
            print(f"Duration: {info['duration']} seconds ({info['duration']//60}:{info['duration']%60:02d})")
            print(f"Uploader: {info['uploader']}")
            print(f"Views: {info['view_count']:,}" if info['view_count'] else "Views: N/A")
            print(f"Upload date: {info['upload_date']}")
            print("=" * 60)
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    if args.segments:
        # Handle multiple segments
        if len(args.segments) % 2 != 0:
            print("Error: --segments requires an even number of time points (start/end pairs)", file=sys.stderr)
            return 1
        
        time_ranges = []
        for i in range(0, len(args.segments), 2):
            time_ranges.append((args.segments[i], args.segments[i+1]))
        
        print(f"Downloading {len(time_ranges)} segments...")
        try:
            output_pattern = args.output.rsplit('.', 1)[0]  # Remove extension
            files = download_multiple_segments(args.url, time_ranges, output_pattern)
            print(f"\n✓ Downloaded {len(files)} segments:")
            for f in files:
                print(f"  - {f}")
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    # Single segment workflow
    if args.start is None or args.end is None:
        print("Error: --start and --end are required (or use --segments for multiple clips)", file=sys.stderr)
        parser.print_help()
        return 1
    
    # Check if any post-processing is needed
    needs_processing = (
        args.crop or
        args.resize or
        args.fade_in > 0 or
        args.fade_out > 0 or
        args.speed != 1.0
    )
    
    try:
        if needs_processing:
            # Use full workflow
            print("Starting complete workflow...")
            result = process_youtube_clip(
                url=args.url,
                start=args.start,
                end=args.end,
                crop_coords=tuple(args.crop) if args.crop else None,
                resize_to=tuple(args.resize) if args.resize else None,
                fade_in=args.fade_in,
                fade_out=args.fade_out,
                speed=args.speed,
                output=args.output,
                keep_temp=args.keep_temp
            )
        else:
            # Simple download
            print("Starting simple download...")
            result = simple_download(args.url, args.start, args.end, args.output)
        
        print(f"\n{'='*60}")
        print(f"✓ SUCCESS! Final output: {result}")
        print(f"{'='*60}")
        return 0
        
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"✗ ERROR: {e}")
        print(f"{'='*60}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
