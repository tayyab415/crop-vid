# Web Interface for YouTube Video Trimmer

## Quick Start

### 1. Install Web Dependencies
```bash
pip install -r requirements.txt
pip install -r requirements-web.txt
```

### 2. Start the Web Server
```bash
python app.py
```

### 3. Open in Browser
Navigate to: **http://localhost:5000**

## Features

### 🎯 User-Friendly Interface
- Clean, modern design
- Real-time video information preview
- Visual feedback for all operations
- File management built-in

### 📹 Video Information
- Get video details before downloading
- View thumbnail, duration, uploader
- Validate time ranges automatically

### ✂️ Basic Operations
- Download specific time segments
- Set start and end times with decimals
- Instant file size feedback

### 🎨 Advanced Options
- **Crop:** Define rectangle coordinates
- **Resize:** Set custom dimensions
- **Fade Effects:** Add fade in/out
- **Speed:** Adjust playback speed

### 📁 File Management
- View all downloaded files
- Download files directly from browser
- Delete unwanted files
- See file sizes and timestamps

## Usage

### Basic Workflow

1. **Enter YouTube URL**
   - Paste any YouTube video URL
   - Click "Get Video Info" to preview

2. **Set Time Range**
   - Start time (in seconds)
   - End time (in seconds)
   - Supports decimals (e.g., 45.5)

3. **Optional: Enable Advanced Options**
   - Click "Advanced Options"
   - Enable crop, resize, or effects
   - Configure parameters

4. **Download & Process**
   - Click "Download & Process Video"
   - Wait for processing (progress shown)
   - Download the result

### Example Uses

**Extract a 15-second clip:**
- URL: `https://youtube.com/watch?v=VIDEO_ID`
- Start: `45`
- End: `60`
- Click "Download & Process Video"

**Crop and resize:**
- Enter URL and times
- Enable "Advanced Options"
- Check "Enable Crop"
- Set coordinates: `100, 100, 500, 400`
- Check "Enable Resize"
- Set dimensions: `1280, 720`
- Click "Download & Process Video"

**Add fade effects:**
- Enter URL and times
- Enable "Advanced Options"
- Set Fade In: `0.5` seconds
- Set Fade Out: `0.5` seconds
- Click "Download & Process Video"

## API Endpoints

### `POST /api/video-info`
Get video information without downloading.

**Request:**
```json
{
  "url": "https://youtube.com/watch?v=VIDEO_ID"
}
```

**Response:**
```json
{
  "success": true,
  "info": {
    "title": "Video Title",
    "duration": 600,
    "uploader": "Channel Name",
    "thumbnail": "https://...",
    "view_count": 1234567
  }
}
```

### `POST /api/download`
Download and process video segment.

**Request:**
```json
{
  "url": "https://youtube.com/watch?v=VIDEO_ID",
  "start": 45,
  "end": 60,
  "crop": [100, 100, 500, 400],
  "resize": [1280, 720],
  "fade_in": 0.5,
  "fade_out": 0.5,
  "speed": 1.5
}
```

**Response:**
```json
{
  "success": true,
  "filename": "video_45_60.mp4",
  "file_size": 2048576,
  "download_url": "/api/download-file/video_45_60.mp4"
}
```

### `GET /api/files`
List all downloaded files.

### `GET /api/download-file/<filename>`
Download a specific file.

### `DELETE /api/delete/<filename>`
Delete a file from the server.

### `GET /health`
Health check endpoint.

## Troubleshooting

### Port Already in Use
If port 5000 is busy, edit `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port
```

### FFmpeg Not Found
Ensure FFmpeg is installed:
```bash
ffmpeg -version
```

Install if needed:
- macOS: `brew install ffmpeg`
- Linux: `sudo apt install ffmpeg`

### Module Import Errors
Install all dependencies:
```bash
pip install -r requirements.txt
pip install -r requirements-web.txt
```

### Video Download Fails
Common issues:
- Invalid YouTube URL
- Video is private or deleted
- Age-restricted content
- Network connectivity

Check the browser console and terminal for detailed error messages.

### Processing Takes Too Long
- Long segments take longer to process
- Post-processing (crop, resize) adds time
- First time may be slower (initializing)
- Consider shorter segments for testing

## Files & Directories

```
crop-vid/
├── app.py                  # Flask web server
├── templates/
│   └── index.html         # Web interface
├── output/                # Downloaded videos (auto-created)
├── requirements-web.txt   # Web dependencies
└── WEB_README.md         # This file
```

## Configuration

### Output Directory
Files are saved to `output/` by default. To change:

Edit `app.py`:
```python
OUTPUT_DIR = Path('/your/custom/path')
```

### Server Settings
```python
app.run(
    debug=True,          # Enable debug mode
    host='0.0.0.0',      # Allow external connections
    port=5000            # Port number
)
```

### Production Deployment
For production, use a proper WSGI server:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Security Notes

⚠️ **This is a development server for testing purposes.**

For production:
- Use a proper WSGI server (gunicorn, uwsgi)
- Add authentication
- Implement rate limiting
- Add input sanitization
- Use HTTPS
- Restrict allowed origins for CORS

## Features Roadmap

Future enhancements:
- [ ] Progress bars for long downloads
- [ ] Multiple video queue
- [ ] Preset configurations
- [ ] Video preview before download
- [ ] Batch operations
- [ ] User accounts
- [ ] API key authentication

## Support

- Check terminal output for detailed logs
- Browser console shows client-side errors
- Test with simple operations first
- Verify FFmpeg is working: `ffmpeg -version`

## License

Same as parent project (MIT License)
