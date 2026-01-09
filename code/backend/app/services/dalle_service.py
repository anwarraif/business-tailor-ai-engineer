"""
DALL-E 3 Service for AI background generation
"""

import logging
import os
import aiohttp
import asyncio
from typing import Optional
from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)


class DalleService:
    """
    Service for generating New Year 2026 themed backgrounds using DALL-E 3

    This service creates visually appealing festive backgrounds that will be
    used as the base layer for the promotional images.
    """

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def generate_background(
        self,
        aspect_ratio: str,
        generation_id: str
    ) -> str:
        """
        Generate a New Year 2026 themed background

        Args:
            aspect_ratio: Desired aspect ratio
            generation_id: Unique ID for this generation

        Returns:
            Path to the generated background image

        Raises:
            Exception: If DALL-E generation fails
        """
        # Determine DALL-E 3 size based on aspect ratio
        dalle_size = self._get_dalle_size(aspect_ratio)

        # Create detailed prompt for New Year 2026 background
        prompt = self._create_background_prompt()

        logger.info(f"[{generation_id}] DALL-E prompt: {prompt}")
        logger.info(f"[{generation_id}] DALL-E size: {dalle_size}")

        try:
            # Generate image with DALL-E 3
            response = await self.client.images.generate(
                model=settings.DALLE_MODEL,
                prompt=prompt,
                size=dalle_size,
                quality=settings.DALLE_QUALITY,
                n=1
            )

            # Get image URL from response
            image_url = response.data[0].url
            logger.info(f"[{generation_id}] DALL-E generated image URL: {image_url}")

            # Download and save the image
            output_path = await self._download_image(
                image_url=image_url,
                generation_id=generation_id
            )

            return output_path

        except Exception as e:
            logger.error(f"[{generation_id}] DALL-E generation failed: {str(e)}")
            raise Exception(f"Failed to generate background with DALL-E: {str(e)}")

    def _create_background_prompt(self) -> str:
        """
        Create a detailed prompt for DALL-E 3 to generate New Year 2026 background

        The prompt is designed to:
        1. Create a festive New Year atmosphere
        2. Leave space for overlays (center for product, corners for logo/text)
        3. Use professional promotional image aesthetics
        4. NOT include text (text will be added programmatically for accuracy)

        Returns:
            Detailed prompt string
        """
        import random

        # Multiple theme variations for diversity
        themes = [
            {
                "colors": "gold, silver, and deep blue",
                "background": "midnight blue to rich purple gradient",
                "elements": "elegant fireworks bursting with sparkling bokeh lights"
            },
            {
                "colors": "champagne gold, rose gold, and white",
                "background": "soft cream to light champagne gradient",
                "elements": "floating golden particles and soft glowing stars"
            },
            {
                "colors": "emerald green, gold, and ivory",
                "background": "deep forest green to warm ivory gradient",
                "elements": "elegant swirling ribbons and shimmering light rays"
            },
            {
                "colors": "royal blue, platinum silver, and white",
                "background": "navy blue to silver gradient",
                "elements": "cascading sparkles and radiant light bursts"
            },
            {
                "colors": "ruby red, gold, and black",
                "background": "rich black to deep red gradient",
                "elements": "luxurious gold dust and festive light streaks"
            }
        ]

        # Randomly select a theme for variety
        theme = random.choice(themes)

        prompt = f"""
A stunning New Year 2026 promotional background image with a festive celebration theme.
The image features {theme['elements']} in {theme['colors']} colors against
a premium {theme['background']}. Subtle confetti particles float throughout the scene.

CRITICAL SAFE ZONES FOR OVERLAY PLACEMENT:
- TOP ZONE (0-25% height): COMPLETELY CLEAR for business name and logo
- UPPER-MIDDLE ZONE (25-55% height): VERY CLEAN minimal space for product image placement
- LOWER ZONE (70-100% height): Open space for promotional text with subtle decorative elements

DECORATIVE ELEMENTS PLACEMENT RULES:
- Place fireworks, sparkles, bokeh ONLY at far LEFT and RIGHT edges (outer 15% on each side)
- Place decorative ribbons, stars ONLY at BOTTOM THIRD (below 65% height)
- Keep ALL corners clean and uncluttered
- ABSOLUTELY NO decorative elements in the CENTER vertical corridor (30-70% width)
- ABSOLUTELY NO numbers, "2026", or any text-like shapes anywhere in the image

The CENTER of the image (both horizontally 30-70% and vertically 20-60%) must be
PRISTINE, EMPTY, and MINIMALIST - like a clean canvas ready for product placement.
Think of it as a "safe zone" that remains completely undecorated.

Background should have subtle gradient and soft ambient lighting, with all busy visual
elements concentrated ONLY at the extreme edges (left/right borders and bottom area).

Professional, modern, luxurious aesthetic. Premium feel with sophisticated restraint.
NO TEXT, NO NUMBERS, NO WORDS, NO "2026" SHAPES - pure abstract visual design only.
"""
        return prompt.strip()

    def _get_dalle_size(self, aspect_ratio: str) -> str:
        """
        Map aspect ratio to DALL-E 3 supported sizes

        DALL-E 3 supports: 1024x1024, 1792x1024, 1024x1792

        Args:
            aspect_ratio: Requested aspect ratio

        Returns:
            DALL-E 3 compatible size string
        """
        width_ratio, height_ratio = map(float, aspect_ratio.split(":"))
        ratio = width_ratio / height_ratio

        if ratio == 1.0:
            return "1024x1024"
        elif ratio > 1.0:
            return "1792x1024"  # Landscape
        else:
            return "1024x1792"  # Portrait

    async def _download_image(self, image_url: str, generation_id: str) -> str:
        """
        Download image from URL and save locally

        Args:
            image_url: URL of the generated image
            generation_id: Unique ID for this generation

        Returns:
            Local file path of downloaded image

        Raises:
            Exception: If download fails
        """
        output_dir = os.path.join(settings.OUTPUT_DIR, "backgrounds")
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, f"bg-{generation_id}.png")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status != 200:
                        raise Exception(f"Failed to download image: HTTP {response.status}")

                    image_data = await response.read()

                    # Save to file
                    with open(output_path, "wb") as f:
                        f.write(image_data)

            logger.info(f"[{generation_id}] Background saved to: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"[{generation_id}] Failed to download image: {str(e)}")
            raise Exception(f"Failed to download generated image: {str(e)}")
