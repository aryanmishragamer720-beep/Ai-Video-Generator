"""
Text-to-Speech Module - Converts generated scripts to audio
"""
import pyttsx3
import os
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TextToSpeech:
    def __init__(self):
        """Initialize TTS engine"""
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 1.0)  # Volume (0-1)
        
        # Set voice (use available voices)
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)  # Use first available voice
        
        logger.info("Text-to-Speech engine initialized")

    def text_to_audio(self, text, output_path=None):
        """
        Convert text to speech and save as audio file
        
        Args:
            text: The text to convert to speech
            output_path: Path to save the audio file (default: auto-generated)
        
        Returns:
            Path to the saved audio file
        """
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"audio_{timestamp}.wav"
        
        try:
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path) / 1024  # KB
                logger.info(f"Audio saved: {output_path} ({file_size:.2f} KB)")
                return output_path
            else:
                logger.error(f"Failed to save audio to {output_path}")
                return None
                
        except Exception as e:
            logger.error(f"Error in text-to-speech conversion: {e}")
            return None

    def get_audio_duration(self, audio_path):
        """
        Estimate audio duration (based on text length and speech rate)
        
        Args:
            audio_path: Path to audio file
        
        Returns:
            Estimated duration in seconds
        """
        try:
            # Rough estimation: average speaking rate is ~150 words per minute
            # We'll use a multiplier based on file properties
            import wave
            with wave.open(audio_path, 'rb') as wav_file:
                frames = wav_file.getnframes()
                rate = wav_file.getframerate()
                duration = frames / float(rate)
                logger.info(f"Audio duration: {duration:.2f} seconds")
                return duration
        except Exception as e:
            logger.error(f"Error getting audio duration: {e}")
            return 0


if __name__ == "__main__":
    tts = TextToSpeech()
    test_text = "Hello! This is a test of the text to speech system. It should sound natural and clear."
    audio_file = tts.text_to_audio(test_text, "test_audio.wav")
    print(f"Audio file created: {audio_file}")
