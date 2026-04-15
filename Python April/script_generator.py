"""
AI Script Generator - Ollama-powered script generation
Uses Ollama for free, local AI text generation. No API keys required!
Download Ollama from: https://ollama.ai
"""
import os
import random
import logging
import requests
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ollama configuration
OLLAMA_API_URL = os.getenv('OLLAMA_API_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama2')  # Or mistral, neural-chat, etc.
OLLAMA_TIMEOUT = 120  # 2 minutes timeout for generation

try:
    import config
    if hasattr(config, 'OLLAMA_API_URL'):
        OLLAMA_API_URL = config.OLLAMA_API_URL
    if hasattr(config, 'OLLAMA_MODEL'):
        OLLAMA_MODEL = config.OLLAMA_MODEL
except ImportError:
    pass

class ScriptGenerator:
    """
    Ollama-powered script generator for video content.
    Generates engaging, informative scripts using free local LLMs.
    
    Setup:
    1. Download Ollama from https://ollama.ai
    2. Run: ollama pull llama2
    3. Ollama will run automatically on http://localhost:11434
    """

    def __init__(self):
        self.api_url = OLLAMA_API_URL
        self.model = OLLAMA_MODEL
        
        # Test connection to Ollama
        try:
            response = requests.get(f"{self.api_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise ConnectionError(f"Ollama not responding. Make sure it's running on {self.api_url}")
            logger.info(f"✓ Connected to Ollama on {self.api_url}")
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.api_url}\n"
                f"Please install Ollama from https://ollama.ai and run it before starting.\n"
                f"Then pull a model: ollama pull {self.model}"
            )

        # Topic categories for random generation
        self.topic_categories = {
            "technology": [
                "artificial intelligence", "machine learning", "quantum computing",
                "blockchain technology", "cybersecurity", "virtual reality",
                "augmented reality", "robotics", "drones", "5G networks",
                "edge computing", "cloud computing", "IoT devices"
            ],
            "science": [
                "space exploration", "climate change", "renewable energy",
                "genetic engineering", "neuroscience", "quantum physics",
                "marine biology", "paleontology", "astrophysics", "biotechnology",
                "nanotechnology", "fusion energy", "dark matter"
            ],
            "nature": [
                "ocean conservation", "wildlife preservation", "climate solutions",
                "sustainable agriculture", "biodiversity", "coral reefs",
                "rainforests", "arctic wildlife", "migration patterns",
                "endangered species", "natural disasters", "weather patterns"
            ],
            "history": [
                "ancient civilizations", "world wars", "industrial revolution",
                "space race", "civil rights movement", "technological revolutions",
                "archaeological discoveries", "historical mysteries",
                "cultural evolution", "scientific breakthroughs"
            ],
            "future": [
                "space tourism", "autonomous vehicles", "smart cities",
                "artificial general intelligence", "extended reality",
                "brain-computer interfaces", "sustainable energy",
                "vertical farming", "personalized medicine", "digital immortality"
            ],
            "health": [
                "mental health awareness", "nutrition science", "exercise benefits",
                "sleep optimization", "stress management", "immune system",
                "aging research", "medical breakthroughs", "pandemic lessons",
                "preventive healthcare", "alternative medicine"
            ]
        }

        logger.info(f"OpenAI Script Generator initialized with model: {self.model}")

    def _create_script_prompt(self, topic: str, word_count: int = 150) -> str:
        """Create a detailed prompt for script generation"""
        return f"""Create an engaging, informative video script about "{topic}".

Requirements:
- Length: Approximately {word_count} words (aim for 45-60 seconds when spoken)
- Style: Conversational, enthusiastic, and educational
- Structure: Hook → Main content → Conclusion
- Tone: Professional yet approachable, like a knowledgeable friend explaining something fascinating
- Include: 2-3 surprising facts, practical insights, and a thought-provoking conclusion
- Format: Natural spoken language, avoid bullet points or formal structure

Make it perfect for a short educational video that keeps viewers engaged and informed.

Script:"""

    def _create_random_topic_prompt(self, word_count: int = 150) -> str:
        """Create a prompt for generating a script with a random interesting topic"""
        categories = list(self.topic_categories.keys())
        category_examples = []
        for cat, topics in self.topic_categories.items():
            category_examples.append(f"{cat.title()}: {', '.join(topics[:3])}...")

        return f"""Create an engaging, informative video script about an interesting topic.

Choose from these categories or create something fascinating:
{chr(10).join(f"- {cat}" for cat in category_examples)}

Requirements:
- Length: Approximately {word_count} words (aim for 30-45 seconds when spoken)
- Style: Conversational, enthusiastic, and educational
- Structure: Hook → Main content → Conclusion
- Tone: Professional yet approachable
- Include: 2-3 surprising facts and practical insights
- Format: Natural spoken language

Make it perfect for a short educational video. Start with an intriguing hook and end with something thought-provoking.

Script:"""

    def generate_script(self, topic: str = "interesting fact", length: int = 150) -> str:
        """
        Generate a script using Ollama locally

        Args:
            topic: The topic to generate a script about
            length: Approximate word count (default 150)

        Returns:
            Generated script text
        """
        try:
            prompt = self._create_script_prompt(topic, length)
            system_prompt = "You are an expert scriptwriter for educational videos. Create engaging, informative content that educates and entertains viewers."
            
            # Format prompt for Ollama
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nScript:"

            response = requests.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": 0.7,
                    "num_predict": 250  # Approximate max tokens
                },
                timeout=OLLAMA_TIMEOUT
            )

            if response.status_code != 200:
                raise Exception(f"Ollama error: {response.text}")

            script = response.json().get("response", "").strip()

            # Clean up the script
            script = self._clean_script(script)

            # Ensure minimum length
            if len(script.split()) < length * 0.7:  # Allow 30% variance
                logger.warning(f"Generated script too short ({len(script.split())} words), regenerating...")
                return self.generate_script(topic, length)  # Retry once

            logger.info(f"Generated script for topic: {topic} ({len(script.split())} words)")
            return script

        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out. The model might be too large for your system.")
            return self._create_fallback_script(topic)
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama. Make sure it's running.")
            return self._create_fallback_script(topic)
        except Exception as e:
            logger.error(f"Error generating script with Ollama: {e}")
            return self._create_fallback_script(topic)

    def generate_random_script(self, length: int = 150) -> str:
        """
        Generate a script with a random interesting topic

        Args:
            length: Approximate word count

        Returns:
            Generated script text
        """
        try:
            prompt = self._create_random_topic_prompt(length)
            system_prompt = "You are a creative content creator who finds fascinating topics and explains them engagingly. Choose topics that are educational, surprising, and relevant to current interests."
            
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nScript:"

            response = requests.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": full_prompt,
                    "stream": False,
                    "temperature": 0.8,  # More creative
                    "num_predict": 250
                },
                timeout=OLLAMA_TIMEOUT
            )

            if response.status_code != 200:
                raise Exception(f"Ollama error: {response.text}")

            script = response.json().get("response", "").strip()
            script = self._clean_script(script)

            # Ensure minimum length
            if len(script.split()) < length * 0.7:
                logger.warning(f"Generated random script too short ({len(script.split())} words), regenerating...")
                return self.generate_random_script(length)

            logger.info(f"Generated random script ({len(script.split())} words)")
            return script

        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out.")
            return self._create_fallback_script("random interesting topic")
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama.")
            return self._create_fallback_script("random interesting topic")
        except Exception as e:
            logger.error(f"Error generating random script with Ollama: {e}")
            return self._create_fallback_script("random interesting topic")

    def _clean_script(self, script: str) -> str:
        """Clean and format the generated script"""
        # Remove any markdown formatting
        script = script.replace('**', '').replace('*', '')

        # Remove "Script:" prefix if present
        if script.lower().startswith('script:'):
            script = script[7:].strip()

        # Remove excessive whitespace
        lines = [line.strip() for line in script.split('\n') if line.strip()]
        script = ' '.join(lines)

        # Ensure it doesn't start with a dash or bullet
        script = script.lstrip('-•* ')

        return script

    def _create_fallback_script(self, topic: str) -> str:
        """Create a basic fallback script if Ollama fails (deterministic based on topic)"""
        fallbacks = [
            f"Did you know that {topic} has been revolutionizing how we think about technology? From groundbreaking discoveries to everyday applications, the impact is truly remarkable. Scientists and engineers continue to push boundaries, creating solutions that were once only dreams. The future of {topic} looks incredibly promising.",

            f"Imagine a world where {topic} changes everything we know. That's not science fiction—it's happening right now. Researchers are making incredible breakthroughs that will shape our future in ways we can barely imagine. The possibilities are endless and absolutely fascinating.",

            f"The story of {topic} is one of innovation and discovery. What started as a simple idea has grown into something that affects millions of lives every day. The journey from concept to reality has been filled with challenges and triumphs that continue to inspire new generations.",

            f"From the smallest details to the biggest breakthroughs, {topic} represents the cutting edge of human ingenuity. Every day brings new insights and applications that expand our understanding of what's possible. The implications for society and technology are profound and far-reaching."
        ]

        # Use hash of topic to deterministically select a fallback (same topic = same script)
        script = fallbacks[hash(topic) % len(fallbacks)]
        logger.warning(f"Using fallback script for topic: {topic} (Ollama not responding)")
        return script

    def get_available_models(self) -> list:
        """Get list of available Ollama models"""
        try:
            response = requests.get(f"{self.api_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [model["name"] for model in models]
            else:
                return [self.model]
        except Exception as e:
            logger.error(f"Error fetching models: {e}")
            return ['llama2', 'mistral', 'neural-chat']  # Common free models


if __name__ == "__main__":
    # Test the script generator
    try:
        generator = ScriptGenerator()
        print("Testing OpenAI Script Generator...")

        # Test specific topic
        script1 = generator.generate_script("artificial intelligence", 120)
        print(f"\nSpecific topic script ({len(script1.split())} words):")
        print(script1[:200] + "...")

        # Test random topic
        script2 = generator.generate_random_script(120)
        print(f"\nRandom topic script ({len(script2.split())} words):")
        print(script2[:200] + "...")

        print("\n✓ OpenAI script generation working correctly!")

    except Exception as e:
        print(f"✗ Error testing script generator: {e}")
        print("Make sure OPENAI_API_KEY is set in your environment or config.py")
