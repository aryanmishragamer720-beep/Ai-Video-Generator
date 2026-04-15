import os
from dotenv import load_dotenv

load_dotenv()

# Ollama API Configuration (for AI script generation)
# Ollama is FREE and runs locally on your computer!
# Download from: https://ollama.ai
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama2')  # llama2, mistral, neural-chat, etc.

# Stable Diffusion Image Generation
# Uses a local Stable Diffusion model for video background creation
# Requires: pip install diffusers transformers accelerate torch safetensors

# Video Configuration
VIDEO_WIDTH = 1920
VIDEO_HEIGHT = 1080
VIDEO_FPS = 30
VIDEO_DURATION = 60  # 60 seconds max
VIDEO_OUTPUT_DIR = 'generated_videos'

# Script Generation
SCRIPT_MIN_LENGTH = 50
SCRIPT_MAX_LENGTH = 500

# Text-to-Speech
TTS_LANGUAGE = 'en'
TTS_SPEED = 1.0

# Pexels API (free stock footage)
PEXELS_API_KEY = os.getenv('PEXELS_API_KEY', '')

# Scheduling
UPLOAD_TIME = '09:00'  # Daily upload time (24-hour format)

# Create output directory if it doesn't exist
os.makedirs(VIDEO_OUTPUT_DIR, exist_ok=True)
