"""
Simple Flask web application for YouTube video trimming.

This provides a user-friendly web interface for testing the video trimming system.
"""

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import sys
import traceback
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from video_downloader import download_video_segment, get_video_info, validate_time_range
from workflow import process_youtube_clip
from post_processor import crop_to_aspect_ratio

app = Flask(__name__)
CORS(app)

# Create output directory
OUTPUT_DIR = Path(__file__).parent / 'output'
OUTPUT_DIR.mkdir(exist_ok=True)

@app.route('/')
def index():
    """Serve the main web interface."""
    return render_template('index.html')

@app.route('/api/video-info', methods=['POST'])
def video_info():
    """Get video information without downloading."""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        info = get_video_info(url)
        
        return jsonify({
            'success': True,
            'info': {
                'title': info['title'],
                'duration': info['duration'],
                'uploader': info['uploader'],
                'thumbnail': info['thumbnail'],
                'view_count': info.get('view_count'),
                'upload_date': info.get('upload_date')
            }
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/download', methods=['POST'])
def download():
    """Download and optionally process video segment."""
    try:
        data = request.json
        url = data.get('url')
        start_time = float(data.get('start', 0))
        end_time = float(data.get('end', 10))
        
        # Optional processing parameters
        crop = data.get('crop')  # [x1, y1, x2, y2] (legacy)
        crop_preset = data.get('crop_preset')  # '16:9', '9:16', '1:1', etc.
        crop_position = data.get('crop_position', 'center')
        resize = data.get('resize')  # [width, height]
        fade_in = float(data.get('fade_in', 0))
        fade_out = float(data.get('fade_out', 0))
        speed = float(data.get('speed', 1.0))
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Validate time range
        if not validate_time_range(start_time, end_time, url):
            return jsonify({'error': 'Invalid time range'}), 400
        
        # Generate output filename
        output_filename = f'video_{int(start_time)}_{int(end_time)}.mp4'
        output_path = OUTPUT_DIR / output_filename
        
        # Process video
        if crop or crop_preset or resize or fade_in > 0 or fade_out > 0 or speed != 1.0:
            # First download the segment
            temp_output = str(output_path).replace('.mp4', '_temp')
            downloaded = download_video_segment(url, start_time, end_time, temp_output)
            
            current_file = downloaded
            
            # Apply crop preset if specified (takes priority)
            if crop_preset:
                print(f"Applying {crop_preset} crop preset...")
                temp_cropped = str(output_path).replace('.mp4', '_cropped.mp4')
                current_file = crop_to_aspect_ratio(
                    current_file, 
                    temp_cropped, 
                    crop_preset, 
                    crop_position
                )
                # Clean up previous temp file
                if os.path.exists(downloaded) and downloaded != current_file:
                    os.remove(downloaded)
            
            # Apply other processing if needed
            if resize or fade_in > 0 or fade_out > 0 or speed != 1.0:
                from workflow import process_youtube_clip
                # Note: We'll need to modify workflow to accept input file
                # For now, use post_processor directly
                from post_processor import resize_video, add_fade, change_speed
                
                if resize:
                    temp_resized = str(output_path).replace('.mp4', '_resized.mp4')
                    current_file = resize_video(current_file, temp_resized, resize[0], resize[1])
                
                if fade_in > 0 or fade_out > 0:
                    temp_faded = str(output_path).replace('.mp4', '_faded.mp4')
                    current_file = add_fade(current_file, temp_faded, fade_in, fade_out)
                
                if speed != 1.0:
                    temp_speed = str(output_path).replace('.mp4', '_speed.mp4')
                    current_file = change_speed(current_file, temp_speed, speed)
            
            # Move final result to output path
            if current_file != str(output_path):
                if os.path.exists(output_path):
                    os.remove(output_path)
                os.rename(current_file, output_path)
            
            # Clean up any remaining temp files
            for pattern in ['_temp', '_cropped', '_resized', '_faded', '_speed']:
                temp_file = str(output_path).replace('.mp4', f'{pattern}.mp4')
                if os.path.exists(temp_file) and temp_file != str(output_path):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
            
            result = str(output_path)
        else:
            # Simple download
            temp_output = str(output_path).replace('.mp4', '')
            result = download_video_segment(url, start_time, end_time, temp_output)
            # Rename if needed
            if result != str(output_path):
                os.rename(result, output_path)
        
        # Get file size
        file_size = os.path.getsize(output_path)
        
        return jsonify({
            'success': True,
            'filename': output_filename,
            'file_size': file_size,
            'download_url': f'/api/download-file/{output_filename}'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/download-file/<filename>')
def download_file(filename):
    """Serve the downloaded video file."""
    try:
        return send_from_directory(OUTPUT_DIR, filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404

@app.route('/api/files', methods=['GET'])
def list_files():
    """List all downloaded files."""
    try:
        files = []
        for f in OUTPUT_DIR.glob('*.mp4'):
            files.append({
                'name': f.name,
                'size': f.stat().st_size,
                'modified': f.stat().st_mtime,
                'url': f'/api/download-file/{f.name}'
            })
        
        # Sort by modified time (newest first)
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({
            'success': True,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/delete/<filename>', methods=['DELETE'])
def delete_file(filename):
    """Delete a downloaded file."""
    try:
        file_path = OUTPUT_DIR / filename
        if file_path.exists():
            file_path.unlink()
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'output_dir': str(OUTPUT_DIR),
        'output_dir_exists': OUTPUT_DIR.exists()
    })

if __name__ == '__main__':
    print("=" * 60)
    print("🎬 YouTube Video Trimmer - Web Interface")
    print("=" * 60)
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Starting server on http://localhost:5001")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5001)
