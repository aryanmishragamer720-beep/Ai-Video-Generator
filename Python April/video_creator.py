"""
Video Creator - Combines audio, text overlays, and background footage
"""
import os
import logging
from datetime import datetime
from moviepy.editor import (
    TextClip, CompositeVideoClip, ColorClip, ImageClip, concatenate_videoclips
)
from PIL import Image, ImageDraw, ImageFont
import requests
import random

from image_generator import ImageGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoCreator:
    def __init__(self, width=1920, height=1080, fps=30):
        self.width = width
        self.height = height
        self.fps = fps
        self.colors = [
            (26, 28, 44),    # Dark blue
            (45, 52, 54),    # Dark gray
            (0, 51, 102),    # Navy
            (34, 34, 34),    # Almost black
            (20, 50, 70),    # Deep navy
        ]
        self.image_generator = ImageGenerator(width=self.width, height=self.height)

    def download_background_image(self, query="abstract", output_path="background.jpg"):
        """
        Download a free background image from Unsplash or use local fallback.
        """
        try:
            # Using Unsplash free API (no key required for basic usage)
            url = f"https://source.unsplash.com/1920x1080/?{query}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
                logger.info(f"Downloaded background image: {output_path}")
                return output_path
        except Exception as e:
            logger.warning(f"Could not download image: {e}")
        
        # Fallback: Create solid color background
        return self._create_placeholder_image(output_path)

    def generate_background_image(self, prompt="abstract background", output_path="background.png"):
        """
        Generate a custom background image from a text prompt.
        """
        try:
            return self.image_generator.generate_image(prompt=prompt, output_path=output_path)
        except Exception as e:
            logger.warning(f"Image generation failed: {e}")
            return self.download_background_image(prompt, output_path.replace('.png', '.jpg'))

    def _create_placeholder_image(self, output_path="background.jpg"):
        """
        Create a placeholder background image with gradient
        
        Args:
            output_path: Where to save the image
        
        Returns:
            Path to the created image
        """
        try:
            color = random.choice(self.colors)
            img = Image.new('RGB', (self.width, self.height), color=color)
            img.save(output_path)
            logger.info(f"Created placeholder background: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error creating placeholder: {e}")
            return None

    def create_video(self, audio_path, script_text, output_path=None, title="AI Generated Video"):
        """
        Create a complete video with audio, text overlays, and background
        
        Args:
            audio_path: Path to the audio file
            script_text: The script text to display as overlay
            output_path: Where to save the video
            title: Title of the video
        
        Returns:
            Path to the created video file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not output_path:
            output_path = f"video_{timestamp}.mp4"
        
        try:
            # Get audio duration
            from moviepy.editor import AudioFileClip
            audio = AudioFileClip(audio_path)
            duration = audio.duration
            logger.info(f"Audio duration: {duration:.2f} seconds")
            
            # Generate multiple background images for dynamic video
            logger.info("Generating dynamic background images for video...")
            background_images = self.image_generator.generate_dynamic_background(
                script_text, duration, output_dir="generated_videos"
            )
            
            if background_images:
                logger.info(f"Generated {len(background_images)} background images")
                
                # Create video clips from images
                image_clips = []
                segment_duration = duration / len(background_images)
                
                for i, img_path in enumerate(background_images):
                    try:
                        # Create clip from image
                        img_clip = ImageClip(img_path).set_duration(segment_duration)
                        
                        # Add fade transitions between images
                        if i > 0:
                            img_clip = img_clip.crossfadein(0.5)  # 0.5 second fade in
                        if i < len(background_images) - 1:
                            img_clip = img_clip.crossfadeout(0.5)  # 0.5 second fade out
                        
                        image_clips.append(img_clip)
                        
                    except Exception as e:
                        logger.warning(f"Could not create clip from image {img_path}: {e}")
                        # Fallback to solid color
                        fallback_clip = ColorClip(
                            size=(self.width, self.height), 
                            color=random.choice(self.colors)
                        ).set_duration(segment_duration)
                        image_clips.append(fallback_clip)
                
                # Concatenate all image clips
                background = concatenate_videoclips(image_clips, method="compose")
                
            else:
                # Fallback: single background image
                logger.warning("Could not generate dynamic backgrounds, using single image")
                prompt = title if title else "AI generated video"
                if script_text:
                    prompt = script_text.split('.')[0][:80]
                bg_path = self.generate_background_image(prompt, output_path=f"generated_videos/background_{timestamp}.png")
                
                if bg_path:
                    background = ImageClip(bg_path).set_duration(duration)
                else:
                    background = ColorClip(size=(self.width, self.height), color=(40, 40, 40)).set_duration(duration)
            
            # Create title text clip
            try:
                title_clip = (
                    TextClip(title, fontsize=80, color='white', font='Arial', method='caption', size=(self.width-100, None))
                    .set_duration(3)
                    .set_position('center')
                )
            except:
                logger.warning("Could not create title with font, using basic text")
                title_clip = None
            
            # Create script text clip (scrolling/centered)
            try:
                script_clip = (
                    TextClip(script_text, fontsize=50, color='white', font='Arial', method='caption', size=(self.width-200, None))
                    .set_duration(duration - 3)
                    .set_start(3)
                    .set_position('center')
                )
            except:
                logger.warning("Could not create script text, using basic approach")
                script_clip = None
            
            # Build video composition
            clips = [background]
            if title_clip:
                clips.append(title_clip)
            if script_clip:
                clips.append(script_clip)
            
            # Create final video
            final_video = CompositeVideoClip(clips, size=(self.width, self.height))
            
            # Add audio
            final_video = final_video.set_audio(audio)
            
            # Write video file
            logger.info(f"Rendering video to: {output_path}")
            final_video.write_videofile(
                output_path,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            audio.close()
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
                logger.info(f"Video created successfully: {output_path} ({file_size:.2f} MB)")
                return output_path
            else:
                logger.error(f"Failed to create video at {output_path}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating video: {e}")
            import traceback
            traceback.print_exc()
            return None


if __name__ == "__main__":
    creator = VideoCreator()
    # This would require an audio file to test
    # creator.create_video("test_audio.wav", "This is a test video")
    pass
