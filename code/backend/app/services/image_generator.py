"""
Main Image Generator Service
Orchestrates the complete image generation pipeline
"""

import logging
import uuid
from typing import Dict, Tuple

from app.models import GeneratePromoImageRequest
from app.services.dalle_service import DalleService
from app.services.composition_service import ImageCompositionService
from app.config import settings

logger = logging.getLogger(__name__)


class ImageGeneratorService:
    """
    Main service for generating promotional images

    This service implements a hybrid approach:
    1. Generate a New Year 2026 themed background using DALL-E 3
    2. Compose the final image by overlaying:
       - Business logo (top-right)
       - Business name text (top-left)
       - Product image (centered)
       - Promotional text with guaranteed accuracy
    """

    def __init__(self):
        self.dalle_service = DalleService()
        self.composition_service = ImageCompositionService()

    async def generate_promo_image(self, request: GeneratePromoImageRequest) -> Tuple[str, str]:
        """
        Generate a complete promotional image

        Args:
            request: Image generation request

        Returns:
            Tuple of (final_image_url, background_image_url)

        Raises:
            ValueError: If input validation fails
            Exception: If generation fails
        """
        # Generate unique ID for this generation
        generation_id = str(uuid.uuid4())[:8]

        logger.info(f"[{generation_id}] Starting image generation for {request.business_name}")

        try:
            # Step 1: Calculate target dimensions based on aspect ratio
            dimensions = self._calculate_dimensions(request.aspect_ratio)
            logger.info(f"[{generation_id}] Target dimensions: {dimensions}")

            # Step 2: Generate background with DALL-E 3
            logger.info(f"[{generation_id}] Generating New Year 2026 background with DALL-E 3")
            background_path = await self.dalle_service.generate_background(
                aspect_ratio=request.aspect_ratio,
                generation_id=generation_id
            )
            logger.info(f"[{generation_id}] Background generated: {background_path}")

            # Step 3: Compose final image with all elements
            logger.info(f"[{generation_id}] Composing final image with overlays")
            final_image_path = await self.composition_service.compose_image(
                background_path=background_path,
                business_name=request.business_name,
                logo_url=str(request.logo_url),
                product_url=str(request.product_image_url),
                target_dimensions=dimensions,
                generation_id=generation_id
            )
            logger.info(f"[{generation_id}] Final image created: {final_image_path}")

            # Step 4: Generate public URLs
            final_image_url = self._generate_public_url(final_image_path)
            background_image_url = self._generate_public_url(background_path)
            logger.info(f"[{generation_id}] Generation complete: {final_image_url}")

            return final_image_url, background_image_url

        except Exception as e:
            logger.error(f"[{generation_id}] Generation failed: {str(e)}", exc_info=True)
            raise

    def _calculate_dimensions(self, aspect_ratio: str) -> Dict[str, int]:
        """
        Calculate target dimensions based on aspect ratio

        DALL-E 3 only supports specific sizes:
        - 1024x1024 (1:1)
        - 1792x1024 (16:9 landscape)
        - 1024x1792 (9:16 portrait)

        We'll map common aspect ratios to these sizes and then resize as needed.

        Args:
            aspect_ratio: Aspect ratio string (e.g., "9:16", "16:9", "1:1")

        Returns:
            Dictionary with width and height
        """
        width_ratio, height_ratio = map(float, aspect_ratio.split(":"))
        ratio = width_ratio / height_ratio

        # Map to DALL-E 3 supported sizes
        if ratio == 1.0:  # 1:1
            dalle_size = "1024x1024"
            width, height = 1024, 1024
        elif ratio > 1.0:  # Landscape
            dalle_size = "1792x1024"
            # Scale to maintain aspect ratio with height=1024
            width = int(1024 * ratio)
            height = 1024
        else:  # Portrait
            dalle_size = "1024x1792"
            # Scale to maintain aspect ratio with width=1024
            width = 1024
            height = int(1024 / ratio)

        return {
            "width": width,
            "height": height,
            "dalle_size": dalle_size
        }

    def _generate_public_url(self, file_path: str) -> str:
        """
        Generate public URL for the generated image

        In production, this would be a CDN or cloud storage URL.
        For local development, we return a local file path URL.

        Args:
            file_path: Local file path

        Returns:
            Public URL to access the image
        """
        # Extract relative path from output directory
        relative_path = file_path.replace("\\", "/")
        if settings.OUTPUT_DIR in relative_path:
            relative_path = relative_path.split(settings.OUTPUT_DIR)[1].lstrip("/")

        return f"{settings.BASE_URL}/{settings.OUTPUT_DIR}/{relative_path}"
