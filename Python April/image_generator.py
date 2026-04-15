"""
Image Generator - Stable Diffusion backend for video backgrounds.
Uses a local Stable Diffusion pipeline for cinematic scene generation.
"""
import os
import logging
import random
from datetime import datetime
from typing import Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import torch
    import diffusers
    DIFFUSION_AVAILABLE = True
except ImportError:
    DIFFUSION_AVAILABLE = False
    logger.warning(
        "Stable Diffusion support is not installed. "
        "Install with: pip install diffusers transformers accelerate torch safetensors"
    )


class ImageGenerator:
    """
    Image generator using Stable Diffusion for video background creation.
    """

    def __init__(self, width=1024, height=1024, model_name="runwayml/stable-diffusion-v1-5"):
        self.width = width
        self.height = height
        self.model_name = model_name
        self.pipe = None

        if not DIFFUSION_AVAILABLE:
            logger.error(
                "Stable Diffusion packages are not installed. "
                "Install the required packages and restart the app."
            )
        else:
            logger.info("✓ Stable Diffusion image generator ready")

    def _get_device(self):
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    def _load_pipeline(self):
        if self.pipe is not None:
            return self.pipe

        try:
            from diffusers import StableDiffusionPipeline

            device = self._get_device()
            dtype = torch.float16 if device == "cuda" else torch.float32

            logger.info(f"Loading Stable Diffusion pipeline on {device}...")
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_name,
                torch_dtype=dtype,
            )
            self.pipe = self.pipe.to(device)
            logger.info("✓ Stable Diffusion pipeline loaded")
            return self.pipe
        except Exception as e:
            logger.error(f"Failed to load Stable Diffusion pipeline: {e}")
            return None

    def _build_prompt(self, text: str) -> str:
        base = text.strip() or "cinematic abstract background"
        return (
            f"Cinematic, high-detail 16:9 background for: {base}. "
            "Ultra-detailed digital art, vivid lighting, dramatic atmosphere, "
            "rich colors, movie still, high resolution."
        )

    def generate_image(self, prompt: str = "abstract background", output_path: str = "generated_image.png") -> Optional[str]:
        if not DIFFUSION_AVAILABLE:
            logger.error("Stable Diffusion is unavailable. Cannot generate images.")
            return None

        try:
            prompt = self._build_prompt(prompt)
            logger.info(f"Generating Stable Diffusion image: {prompt}")

            pipe = self._load_pipeline()
            if pipe is None:
                return None

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            result = pipe(prompt, num_inference_steps=25, guidance_scale=7.5)
            image = result.images[0]
            image.save(output_path)

            logger.info(f"✓ Image saved: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return None

    def generate_video_images(self, script_text: str, num_images: int = 3, output_dir: str = "generated_videos") -> list:
        """
        Generate multiple images optimized for video use

        Args:
            script_text: The video script to base images on
            num_images: Number of images to generate (default 3 for video segments)
            output_dir: Directory to save images

        Returns:
            List of generated image paths
        """
        if not DIFFUSION_AVAILABLE:
            logger.warning("Stable Diffusion not available, using fallback image generation")
            return self._generate_fallback_images(script_text, num_images, output_dir)

        try:
            os.makedirs(output_dir, exist_ok=True)

            sentences = [s.strip() for s in script_text.split('.') if s.strip()]
            prompts = []
            if len(sentences) < num_images:
                base_prompt = script_text[:120]
                for i in range(num_images):
                    variation = f"{base_prompt} — cinematic background, futuristic digital art, vibrant details"
                    prompts.append(variation)
            else:
                chunk_size = max(1, len(sentences) // num_images)
                for i in range(num_images):
                    start_idx = i * chunk_size
                    end_idx = start_idx + chunk_size if i < num_images - 1 else len(sentences)
                    segment = '. '.join(sentences[start_idx:end_idx])
                    prompts.append(
                        f"{segment} — cinematic background, ultra-detailed digital art, dramatic lighting, 16:9 aspect ratio"
                    )

            generated_images = []
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            for i, prompt in enumerate(prompts):
                try:
                    logger.info(f"Generating video image {i+1}/{num_images}: {prompt[:50]}...")
                    image_filename = f"{output_dir}/video_image_{timestamp}_{i+1}.png"
                    image_path = self.generate_image(prompt=prompt, output_path=image_filename)
                    if image_path:
                        generated_images.append(image_path)
                        logger.info(f"✓ Generated video image {i+1}: {image_path}")
                    else:
                        logger.warning(f"Failed to generate video image {i+1}")
                except Exception as e:
                    logger.error(f"Error generating video image {i+1}: {e}")

            logger.info(f"Generated {len(generated_images)} video images")
            return generated_images
        except Exception as e:
            logger.error(f"Error generating video images: {e}")
            return self._generate_fallback_images(script_text, num_images, output_dir)

    def _generate_fallback_images(self, script_text: str, num_images: int, output_dir: str) -> list:
        """
        Generate basic fallback images when Stable Diffusion is not available

        Args:
            script_text: Script text (used for color variation)
            num_images: Number of images to generate
            output_dir: Output directory

        Returns:
            List of generated image paths
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            import random

            os.makedirs(output_dir, exist_ok=True)
            generated_images = []
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            base_colors = [
                (26, 35, 126),
                (56, 142, 60),
                (211, 47, 47),
                (123, 31, 162),
                (255, 152, 0),
                (0, 121, 107),
                (69, 90, 100),
                (121, 85, 72),
            ]

            words = script_text.split()[:5]
            title_text = " ".join(words).upper()

            for i in range(num_images):
                try:
                    img = Image.new('RGB', (self.width, self.height), color='white')
                    draw = ImageDraw.Draw(img)
                    color1 = random.choice(base_colors)
                    color2 = tuple(min(255, c + 50) for c in color1)

                    for y in range(self.height):
                        ratio = y / self.height
                        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                        draw.line([(0, y), (self.width, y)], fill=(r, g, b))

                    try:
                        font = ImageFont.load_default()
                    except:
                        font = None

                    bbox = draw.textbbox((0, 0), title_text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                    x = (self.width - text_width) // 2
                    y = (self.height - text_height) // 2

                    draw.text((x + 2, y + 2), title_text, fill='black', font=font)
                    draw.text((x, y), title_text, fill='white', font=font)

                    image_path = f"{output_dir}/video_image_{timestamp}_{i+1}.png"
                    img.save(image_path, 'PNG')
                    generated_images.append(image_path)
                    logger.info(f"✓ Generated fallback image {i+1}: {image_path}")
                except Exception as e:
                    logger.error(f"Error generating fallback image {i+1}: {e}")

            logger.info(f"Generated {len(generated_images)} fallback images")
            return generated_images
        except ImportError:
            logger.error("PIL not available for fallback image generation")
            return []
        except Exception as e:
            logger.error(f"Error in fallback image generation: {e}")
            return []

    def generate_dynamic_background(self, script_text: str, duration: float, output_dir: str = "generated_videos") -> list:
        """
        Generate a sequence of images for dynamic video background

        Args:
            script_text: Video script
            duration: Video duration in seconds
            output_dir: Output directory

        Returns:
            List of image paths for video frames
        """
        images_per_minute = 12
        num_images = max(1, int((duration / 60) * images_per_minute))
        num_images = min(num_images, 10)

        logger.info(f"Generating {num_images} dynamic background images for {duration:.2f}s video")
        return self.generate_video_images(script_text, num_images, output_dir)


if __name__ == "__main__":
    generator = ImageGenerator()
    path = generator.generate_image("Futuristic AI landscape with glowing waves", "test_background.png")
    print(f"Generated image at: {path}")
