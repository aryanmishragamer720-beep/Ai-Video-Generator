"""
Web Frontend for AI Video Bot - Flask Application
Provides web interface to manage video generation and uploads
"""
import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path

print("Starting AI Video Bot Frontend...")
print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")

# Add user packages to path for Windows
user_packages = os.path.join(os.path.expanduser('~'), 'AppData', 'Local', 'Packages', 'PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0', 'LocalCache', 'local-packages', 'Python313', 'site-packages')
if os.path.exists(user_packages):
    sys.path.insert(0, user_packages)
    print(f"Added user packages path: {user_packages}")

try:
    from flask import Flask, render_template, request, jsonify, send_file
    # from flask_cors import CORS
    import threading
    print("✓ Flask imported successfully")
except ImportError as e:
    print(f"✗ Failed to import Flask: {e}")
    sys.exit(1)

try:
    # from text_to_speech import TextToSpeech
    print("✓ TextToSpeech import skipped")
except ImportError as e:
    print(f"✗ Failed to import TextToSpeech: {e}")
    TextToSpeech = None

try:
    import config
    print("✓ Config imported successfully")
except ImportError as e:
    print(f"✗ Failed to import config: {e}")
    # Create minimal config
    class Config:
        UPLOAD_TIME = '09:00'
        VIDEO_WIDTH = 1920
        VIDEO_HEIGHT = 1080
        VIDEO_FPS = 30
        TTS_SPEED = 1.0
    config = Config()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
# CORS(app)  # Temporarily disabled

# Initialize modules (lazy load to avoid import issues)
script_gen = None  # Lazy loaded
tts = None  # TextToSpeech() if TextToSpeech else None
video_creator = None  # Lazy loaded

print("✓ Flask app initialized")
print(f"✓ TTS: {'Available' if tts else 'Not available'}")

# Store upload history
HISTORY_FILE = 'upload_history.json'
SETTINGS_FILE = 'settings.json'

def load_json(filepath):
    """Load JSON file safely"""
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return json.load(f)
    except:
        pass
    return {}

def save_json(filepath, data):
    """Save JSON file safely"""
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving {filepath}: {e}")
        return False

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    return send_file('static/favicon.ico', mimetype='image/vnd.microsoft.icon')

@app.route('/')
def dashboard():
    """Main dashboard page"""
    print("Serving dashboard page...")
    return render_template('dashboard.html')


@app.route('/api/status')
def get_status():
    """Get current bot status and statistics"""
    try:
        history = load_json(HISTORY_FILE)
        
        stats = {
            'total_uploads': len(history),
            'last_upload': None,
            'next_upload': config.UPLOAD_TIME,
            'bot_running': True,
            'videos_today': 0
        }
        
        if history:
            latest = sorted(history.values(), key=lambda x: x.get('timestamp', ''), reverse=True)[0]
            stats['last_upload'] = latest.get('timestamp')
        
        # Count videos from today
        today = datetime.now().strftime("%Y-%m-%d")
        stats['videos_today'] = sum(1 for v in history.values() if v.get('timestamp', '').startswith(today))
        
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/history')
def get_history():
    """Get upload history"""
    try:
        history = load_json(HISTORY_FILE)
        
        # Convert to list and sort by timestamp
        history_list = [
            {
                'id': k,
                'title': v.get('title', 'Untitled'),
                'video_path': v.get('video_path', ''),
                'download_url': f'/api/download-video/{k}',
                'timestamp': v.get('timestamp', ''),
                'script_preview': v.get('script', '')[:100] + '...' if v.get('script') else 'N/A',
                'file_exists': os.path.exists(v.get('video_path', '')) if v.get('video_path') else False
            }
            for k, v in history.items()
        ]
        
        # Sort by timestamp, newest first
        history_list.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify(history_list)
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-script', methods=['POST', 'GET'])
def generate_script():
    """Generate a new AI script based on topic"""
    global script_gen
    try:
        # Lazy load script generator
        if script_gen is None:
            try:
                from script_generator import ScriptGenerator
                script_gen = ScriptGenerator()
                logger.info("ScriptGenerator loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load ScriptGenerator: {e}")
                return jsonify({'error': f'Script generation not available: {str(e)}'}), 500
        
        # Get topic from request
        topic = "interesting technology topic"
        
        if request.method == 'POST':
            data = request.json or {}
            topic = data.get('topic', topic).strip()
        elif request.args:
            topic = request.args.get('topic', topic).strip()
        
        if not topic or len(topic) < 2:
            return jsonify({'error': 'Please provide a valid topic'}), 400
        
        # Generate script based on topic (shorter video by default)
        script = script_gen.generate_script(topic, length=100)
        
        return jsonify({
            'success': True,
            'script': script,
            'length': len(script.split()),
            'topic': topic
        })
    except Exception as e:
        logger.error(f"Error generating script: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-video-images', methods=['POST'])
def generate_video_images():
    """Generate multiple images optimized for video backgrounds"""
    try:
        from image_generator import ImageGenerator

        # Get parameters from request
        data = request.json or {}
        script_text = data.get('script', '').strip()
        num_images = data.get('num_images', 3)
        num_images = max(1, min(num_images, 10))  # Limit to 1-10 images
        
        if not script_text or len(script_text) < 10:
            return jsonify({'error': 'Please provide a script with at least 10 characters'}), 400
        
        # Create images directory if needed
        os.makedirs('generated_videos', exist_ok=True)
        
        # Generate video images
        generator = ImageGenerator(width=1920, height=1080)
        image_paths = generator.generate_video_images(
            script_text=script_text, 
            num_images=num_images, 
            output_dir="generated_videos"
        )
        
        if not image_paths:
            return jsonify({
                'error': 'Failed to generate video images',
                'help': 'Stable Diffusion or fallback generation failed. Install required packages and ensure PIL is available.'
            }), 500
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_urls = []
        for i, path in enumerate(image_paths):
            image_urls.append(f"/api/serve-image/{timestamp}_{i+1}")
        
        return jsonify({
            'success': True,
            'images': image_urls,
            'image_paths': image_paths,
            'num_images': len(image_paths),
            'script_preview': script_text[:100] + "..." if len(script_text) > 100 else script_text,
            'timestamp': timestamp
        })
    except Exception as e:
        logger.error(f"Error generating video images: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/create-video', methods=['POST'])
def create_video():
    """Create a video from script (asynchronous)"""
    global video_creator
    try:
        data = request.json
        script = data.get('script', '')
        title = data.get('title', 'AI Generated Video')
        
        if not script:
            return jsonify({'error': 'Script is required'}), 400
        
        # Lazy load video creator
        if video_creator is None:
            try:
                from video_creator import VideoCreator
                video_creator = VideoCreator()
                logger.info("VideoCreator loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load VideoCreator: {e}")
                return jsonify({'error': f'Video creation not available: {str(e)}'}), 500
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Run in background thread
        def process_video():
            try:
                logger.info(f"Creating video: {title}")
                
                # TTS
                audio_file = f"generated_videos/audio_{timestamp}.wav"
                audio_path = tts.text_to_audio(script, audio_file)
                
                if not audio_path:
                    logger.error("Failed to generate audio")
                    return
                
                # Video creation
                video_file = f"generated_videos/video_{timestamp}.mp4"
                video_path = video_creator.create_video(
                    audio_path=audio_path,
                    script_text=script,
                    output_path=video_file,
                    title=title
                )
                
                if video_path:
                    logger.info(f"Video created: {video_path}")
                    
                    # Save to history
                    history = load_json(HISTORY_FILE)
                    history[timestamp] = {
                        'title': title,
                        'video_path': video_path,
                        'audio_path': audio_path,
                        'script': script,
                        'timestamp': datetime.now().isoformat()
                    }
                    save_json(HISTORY_FILE, history)
                    
            except Exception as e:
                logger.error(f"Error in process_video: {e}")
        
        thread = threading.Thread(target=process_video)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Video creation started',
            'job_id': timestamp
        })
        
    except Exception as e:
        logger.error(f"Error in create_video: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-video/<video_id>')
def download_video(video_id):
    """Download a generated video"""
    try:
        history = load_json(HISTORY_FILE)
        if video_id not in history:
            return jsonify({'error': 'Video not found'}), 404

        video_info = history[video_id]
        video_path = video_info.get('video_path')

        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'Video file not found'}), 404

        # Return the video file for download
        return send_file(
            video_path,
            as_attachment=True,
            download_name=f"{video_info.get('title', 'AI_Video')}.mp4",
            mimetype='video/mp4'
        )

    except Exception as e:
        logger.error(f"Error downloading video: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/settings')
def get_settings():
    """Get bot settings"""
    try:
        settings = {
            'upload_time': config.UPLOAD_TIME,
            'video_width': config.VIDEO_WIDTH,
            'video_height': config.VIDEO_HEIGHT,
            'video_fps': config.VIDEO_FPS,
            'tts_speed': config.TTS_SPEED
        }
        return jsonify(settings)
    except Exception as e:
        logger.error(f"Error getting settings: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs')
def get_logs():
    """Get recent logs"""
    try:
        log_file = 'ai_video_bot.log'
        logs = []
        
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                lines = f.readlines()
                logs = lines[-100:]  # Last 100 lines
        
        return jsonify({'logs': logs})
    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete-video/<video_id>', methods=['DELETE'])
def delete_video(video_id):
    """Delete a generated video"""
    try:
        history = load_json(HISTORY_FILE)
        
        if video_id not in history:
            return jsonify({'error': 'Video not found'}), 404
        
        video_info = history[video_id]
        
        # Delete files
        for key in ['video_path', 'audio_path']:
            path = video_info.get(key)
            if path and os.path.exists(path):
                os.remove(path)
                logger.info(f"Deleted: {path}")
        
        # Remove from history
        del history[video_id]
        save_json(HISTORY_FILE, history)
        
        return jsonify({'success': True, 'message': 'Video deleted'})
        
    except Exception as e:
        logger.error(f"Error deleting video: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system-info')
def system_info():
    """Get system information"""
    try:
        import psutil
        import platform
        
        info = {
            'os': platform.system(),
            'python_version': platform.python_version(),
            'cpu_percent': psutil.cpu_percent(),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_free_gb': psutil.disk_usage('/').free / (1024**3),
            'generated_videos': len([f for f in os.listdir('generated_videos') if f.endswith('.mp4')])
        }
        return jsonify(info)
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/serve-image/<timestamp>')
def serve_image(timestamp):
    """Serve generated image"""
    try:
        # Handle both single images and multiple video images
        if '_' in timestamp:
            # Multiple video images: timestamp_index format
            base_timestamp, index = timestamp.rsplit('_', 1)
            image_path = f"generated_videos/video_image_{base_timestamp}_{index}.png"
        else:
            # Single image: legacy format
            image_path = f"generated_videos/image_{timestamp}.png"
        
        if os.path.exists(image_path):
            return send_file(image_path, mimetype='image/png')
        else:
            return jsonify({'error': 'Image not found'}), 404
    except Exception as e:
        logger.error(f"Error serving image: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting AI Video Bot Frontend server...")
    print("Access at: http://127.0.0.1:8080")
    try:
        app.run(debug=True, host='0.0.0.0', port=8080, threaded=False)
    except Exception as e:
        print(f"Failed to start server: {e}")
        import traceback
        traceback.print_exc()
