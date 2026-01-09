"""
Image generator service - Core business logic for AI image generation.
Uses DALL-E 3 for background + Pillow for precise text/image overlay.
"""

import base64
import io
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont
from openai import AsyncOpenAI
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import ImageGenerationError, ValidationError
from app.models.ocr import OCRResult
from app.utils.prompt_templates import (
    DALLE_BACKGROUND_PROMPT,
    OCR_VALIDATION_PROMPT,
    ALTERNATIVE_PROMPTS
)
from app.utils.validators import parse_ocr_response, calculate_aspect_dimensions


class PromptBuilder:
    """
    Builds dynamic prompts for DALL-E 3 based on input parameters.
    """

    @staticmethod
    def build_background_prompt(
        aspect_ratio: str,
        variation: int = 0
    ) -> Tuple[str, int, int]:
        """
        Build DALL-E 3 prompt for festive background.

        Args:
            aspect_ratio: Aspect ratio string (e.g., "9:16")
            variation: Prompt variation number (0-2)

        Returns:
            Tuple[str, int, int]: (prompt, width, height)
        """
        width, height = calculate_aspect_dimensions(aspect_ratio)

        if variation > 0 and variation <= len(ALTERNATIVE_PROMPTS):
            prompt = ALTERNATIVE_PROMPTS[variation - 1]
        else:
            prompt = DALLE_BACKGROUND_PROMPT.format(
                width=width,
                height=height,
                aspect_ratio=aspect_ratio
            )

        logger.debug(f"Built prompt (variation {variation}): {prompt[:100]}...")
        return prompt, width, height


class DallEGenerator:
    """
    DALL-E 3 image generation service.
    """

    def __init__(self, client: AsyncOpenAI):
        """
        Initialize DALL-E generator.

        Args:
            client: AsyncOpenAI client instance
        """
        self.client = client

    async def generate_background(
        self,
        prompt: str,
        width: int,
        height: int
    ) -> Image.Image:
        """
        Generate background image using DALL-E 3.

        Args:
            prompt: Generation prompt
            width: Image width
            height: Image height

        Returns:
            PIL.Image.Image: Generated background image

        Raises:
            ImageGenerationError: If generation fails
        """
        try:
            # Determine size parameter for DALL-E 3
            if width == height:
                size = "1024x1024"
            elif width > height:
                size = "1792x1024"
            else:
                size = "1024x1792"

            logger.info(f"Generating DALL-E 3 image: {size}")

            response = await self.client.images.generate(
                model=settings.DALLE_MODEL,
                prompt=prompt,
                size=size,
                quality=settings.DALLE_QUALITY,
                n=1
            )

            # Get image URL and download
            image_url = response.data[0].url
            logger.info(f"DALL-E 3 image generated: {image_url}")

            # Download the generated image
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as resp:
                    if resp.status != 200:
                        raise ImageGenerationError("Failed to download generated image")
                    content = await resp.read()
                    image = Image.open(io.BytesIO(content))

            logger.info(f"Background generated successfully: {image.size}")
            return image

        except Exception as e:
            logger.error(f"DALL-E 3 generation error: {e}")
            raise ImageGenerationError(f"Failed to generate background: {str(e)}")

    async def detect_unwanted_text_in_background(
        self,
        background_image: Image.Image
    ) -> tuple[bool, str]:
        """
        Detect if DALL-E generated unwanted text in the background.

        Args:
            background_image: The generated background image

        Returns:
            tuple: (has_text: bool, detected_text: str)
        """
        try:
            from app.utils.prompt_templates import BACKGROUND_TEXT_DETECTION_PROMPT
            import base64

            # Convert image to base64 for GPT-4o-mini Vision
            buffered = io.BytesIO()
            background_image.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

            logger.info("Checking background for unwanted text using GPT-4o-mini Vision...")

            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": BACKGROUND_TEXT_DETECTION_PROMPT},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{img_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500
            )

            analysis = response.choices[0].message.content
            logger.info(f"Background text detection result: {analysis}")

            # Check if text was detected
            has_text = "YES" in analysis.upper() and ("text" in analysis.lower() or "number" in analysis.lower() or "letter" in analysis.lower())

            return has_text, analysis

        except Exception as e:
            logger.error(f"Background text detection failed: {str(e)}")
            # If detection fails, assume no text (don't block the process)
            return False, ""

    async def clean_background_with_darkening(
        self,
        background_image: Image.Image
    ) -> Image.Image:
        """
        Clean unwanted text from background by applying blur and dark gradient.
        This hides any text that DALL-E might have generated.

        Args:
            background_image: Background with unwanted text

        Returns:
            PIL.Image.Image: Cleaned background
        """
        try:
            from PIL import ImageFilter, ImageEnhance

            logger.info("Cleaning background: applying blur + dark gradient...")

            # Create a copy
            cleaned = background_image.copy()

            # Apply Gaussian blur to soften any text
            cleaned = cleaned.filter(ImageFilter.GaussianBlur(radius=5))

            # Darken the image slightly to hide text
            enhancer = ImageEnhance.Brightness(cleaned)
            cleaned = enhancer.enhance(0.7)  # Reduce brightness to 70%

            # Apply additional dark gradient to bottom zone (where text usually appears)
            width, height = cleaned.size
            overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)

            # Dark gradient from 60% to 100% height
            bottom_start = int(height * 0.60)
            gradient_height = height - bottom_start

            for i in range(gradient_height):
                alpha = int(100 * (i / gradient_height))  # 0 to 100 alpha
                y = bottom_start + i
                draw.rectangle([0, y, width, y + 1], fill=(0, 0, 0, alpha))

            # Paste overlay
            if cleaned.mode != 'RGBA':
                cleaned = cleaned.convert('RGBA')
            cleaned.paste(overlay, (0, 0), overlay)

            logger.info("Background cleaned successfully")
            return cleaned.convert('RGB')

        except Exception as e:
            logger.error(f"Background cleaning failed: {str(e)}")
            return background_image


class ImageComposer:
    """
    Composes final promotional image with text and image overlays.
    This ensures 100% text accuracy and precise layout control.
    """

    @staticmethod
    def compose_promo_image_with_layers(
        background: Image.Image,
        logo: Image.Image,
        product: Image.Image,
        business_name: str
    ) -> dict:
        """
        Compose promotional image and return all layers separately.
        Uses NEW CLEAN LAYOUT with no overlaps.

        Returns:
            dict: Dictionary containing:
                - background: Original background image
                - product_overlay: Background + logo + product + business name
                - text_overlay: Transparent image with only promotional text
                - final: Complete composed image
        """
        width, height = background.size

        # Layer 1: Background (original)
        layer_background = background.copy()

        # Layer 2: Product overlay (background + logo + product + business name)
        layer_product = background.copy()
        draw_product = ImageDraw.Draw(layer_product)

        # Load fonts (PROMOTION TEXT DOMINANT)
        try:
            font_discount = ImageFont.truetype("arial.ttf", size=int(height * 0.12))
            font_large = ImageFont.truetype("arial.ttf", size=int(height * 0.09))
            font_medium = ImageFont.truetype("arial.ttf", size=int(height * 0.06))
            font_business = ImageFont.truetype("arial.ttf", size=int(height * 0.04))
        except:
            logger.warning("Arial font not found, using default font")
            font_discount = ImageFont.load_default()
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_business = ImageFont.load_default()

        # === TOP ZONE (10-15%): Place business name (top-left, 10% from top)
        business_pos = (int(width * 0.05), int(height * 0.10))
        ImageComposer._draw_text_with_outline(
            draw_product, business_pos, business_name, font_business, "white", "black", outline_width=3
        )

        # Place logo (top-right, max 8% of width, 10% from top)
        logo_max_size = int(width * 0.08)  # Logo must not exceed 8% of image width
        logo_resized = ImageComposer._resize_maintain_aspect(logo, logo_max_size, logo_max_size)
        logo_pos = (width - logo_resized.width - int(width * 0.05), int(height * 0.10))
        layer_product.paste(logo_resized, logo_pos, logo_resized if logo_resized.mode == "RGBA" else None)

        # === CENTER ZONE (35-40%): Place product EXACTLY at visual center (37.5%)
        product_size = int(min(width, height) * 0.35)  # LARGER than text/logo
        product_resized = ImageComposer._resize_maintain_aspect(product, product_size, product_size)
        product_center_y = int(height * 0.375)
        product_pos = (
            (width - product_resized.width) // 2,
            product_center_y - (product_resized.height // 2)
        )

        # Add subtle shadow to product
        shadow_offset = 8
        shadow = Image.new('RGBA', layer_product.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow)
        for offset in range(shadow_offset, 0, -1):
            alpha = int(30 * (shadow_offset - offset) / shadow_offset)
            shadow_box = [
                product_pos[0] - offset, product_pos[1] - offset,
                product_pos[0] + product_resized.width + offset,
                product_pos[1] + product_resized.height + offset
            ]
            shadow_draw.rectangle(shadow_box, fill=(0, 0, 0, alpha))
        layer_product.paste(shadow, (0, 0), shadow)
        layer_product.paste(product_resized, product_pos, product_resized if product_resized.mode == "RGBA" else None)

        # Layer 3: Text overlay (transparent with only text)
        layer_text = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw_text = ImageDraw.Draw(layer_text)

        # === BOTTOM ZONE (70-95%): PROMOTIONAL TEXT - Grouped BELOW Product
        text_block_start = int(height * 0.70)  # Start at 70%
        line_spacing = int(height * 0.085)  # Compact spacing within text group

        # Draw DARK background box for maximum contrast (occupies ~25% of height)
        box_padding = int(width * 0.03)
        box_top = text_block_start - int(height * 0.02)
        box_bottom = min(int(height * 0.95), text_block_start + (line_spacing * 2) + int(height * 0.12))
        box_rect = [box_padding, box_top, width - box_padding, box_bottom]
        draw_text.rectangle(box_rect, fill=(0, 0, 0, 200))

        # "Happy New Year 2026" - Supporting text
        text_ny = "Happy New Year 2026"
        text_ny_pos = (width // 2, text_block_start)
        ImageComposer._draw_centered_text_with_outline(
            draw_text, text_ny_pos, text_ny, font_large, "gold", "black", outline_width=6
        )

        # "50% DISCOUNT" - PRIMARY FOCUS (HUGE)
        text_discount = "50% DISCOUNT"
        text_discount_pos = (width // 2, text_block_start + line_spacing)
        ImageComposer._draw_centered_text_with_outline(
            draw_text, text_discount_pos, text_discount, font_discount, "yellow", "black", outline_width=7
        )

        # "All Services & Products" - Supporting detail
        text_services = "All Services & Products"
        text_services_pos = (width // 2, text_block_start + (line_spacing * 2))
        ImageComposer._draw_centered_text_with_outline(
            draw_text, text_services_pos, text_services, font_medium, "white", "black", outline_width=5
        )

        # Layer 4: Final composed (product layer + text layer)
        layer_final = layer_product.copy()
        if layer_text.mode == "RGBA":
            layer_final.paste(layer_text, (0, 0), layer_text)
        else:
            layer_final.paste(layer_text, (0, 0))

        logger.info("✓ All layers composed with CLEAN LAYOUT - No overlap")

        return {
            "background": layer_background,
            "product_overlay": layer_product,
            "text_overlay": layer_text,
            "final": layer_final
        }

    @staticmethod
    def compose_promo_image(
        background: Image.Image,
        logo: Image.Image,
        product: Image.Image,
        business_name: str
    ) -> Image.Image:
        """
        Compose final promotional image with all elements.

        NEW CLEAN LAYOUT (No Overlap):
        ================================
        TOP AREA (0-15%):
          - Business name: Top-left corner (5%, 5%)
          - Logo: Top-right corner (extracted, clean)

        UPPER-MIDDLE AREA (20-30%):
          - "Happy New Year 2026": Large text, above product

        CENTER AREA (35-60%):
          - Product: Center, extracted with clean background

        BOTTOM AREA (75-95%):
          - "50% Discount": Clear, readable
          - "All Services & Products": Below discount text
        ================================

        Args:
            background: Festive background image
            logo: Business logo image
            product: Product image
            business_name: Business name text

        Returns:
            PIL.Image.Image: Final composed image with structured layout
        """
        width, height = background.size
        canvas = background.copy()

        # Create drawing context
        draw = ImageDraw.Draw(canvas)

        # Load fonts (PROMOTION TEXT MUST BE DOMINANT)
        try:
            # PROMO TEXT - VERY LARGE for maximum visibility
            font_discount = ImageFont.truetype("arial.ttf", size=int(height * 0.12))  # "50% Discount" - HUGE!
            font_large = ImageFont.truetype("arial.ttf", size=int(height * 0.09))  # "Happy New Year" - Large
            font_medium = ImageFont.truetype("arial.ttf", size=int(height * 0.06))  # "All Services" - Medium
            font_business = ImageFont.truetype("arial.ttf", size=int(height * 0.04))  # Business name - Small
        except:
            logger.warning("Arial font not found, using default font")
            font_discount = ImageFont.load_default()
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_business = ImageFont.load_default()

        # === TOP ZONE (10-15%): Logo & Business Name ===

        # 1. Place business name (top-left corner, 10% from top)
        business_pos = (int(width * 0.05), int(height * 0.10))
        ImageComposer._draw_text_with_outline(
            draw, business_pos, business_name, font_business, "white", "black", outline_width=3
        )
        logger.info(f"Business name placed at: {business_pos}")

        # 2. Place logo (top-right corner, max 8% of width, 10% from top)
        logo_max_size = int(width * 0.08)  # Logo must not exceed 8% of image width
        logo_resized = ImageComposer._resize_maintain_aspect(logo, logo_max_size, logo_max_size)
        logo_pos = (width - logo_resized.width - int(width * 0.05), int(height * 0.10))
        canvas.paste(logo_resized, logo_pos, logo_resized if logo_resized.mode == "RGBA" else None)
        logger.info(f"Logo placed at: {logo_pos}, size: {logo_resized.size}")

        # === CENTER ZONE (35-40%): Product Image - PRIMARY FOCAL POINT ===

        # 3. Place product EXACTLY at visual center (37.5% from top)
        product_size = int(min(width, height) * 0.35)  # 35% of canvas - LARGER than text/logo
        product_resized = ImageComposer._resize_maintain_aspect(product, product_size, product_size)

        # Position: EXACTLY centered horizontally and vertically at 37.5% (middle of 35-40% zone)
        product_center_y = int(height * 0.375)
        product_pos = (
            (width - product_resized.width) // 2,
            product_center_y - (product_resized.height // 2)
        )

        # Add subtle shadow/glow to separate product from background
        shadow_offset = 8
        shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow)

        # Draw soft shadow around product
        for offset in range(shadow_offset, 0, -1):
            alpha = int(30 * (shadow_offset - offset) / shadow_offset)  # Gradual fade
            shadow_box = [
                product_pos[0] - offset,
                product_pos[1] - offset,
                product_pos[0] + product_resized.width + offset,
                product_pos[1] + product_resized.height + offset
            ]
            shadow_draw.rectangle(shadow_box, fill=(0, 0, 0, alpha))

        canvas.paste(shadow, (0, 0), shadow)
        canvas.paste(product_resized, product_pos, product_resized if product_resized.mode == "RGBA" else None)
        logger.info(f"Product placed EXACTLY at center: {product_pos}, size: {product_resized.size}")

        # === BOTTOM ZONE (70-95%): PROMOTIONAL TEXT - Grouped BELOW Product ===
        # This zone must occupy 25-30% of total height
        # Text order: "Happy New Year 2026" → "50% Discount" → "All Services/Products"

        # Visual Hierarchy: PROMO TEXT > Product > Background
        text_block_start = int(height * 0.70)  # Start at 70% (directly below product zone)
        line_spacing = int(height * 0.085)  # Compact spacing within text group

        # Calculate text box dimensions (should occupy ~25% of height: 70-95%)
        box_padding = int(width * 0.03)
        box_top = text_block_start - int(height * 0.02)  # Small padding above first text
        box_bottom = min(int(height * 0.95), text_block_start + (line_spacing * 2) + int(height * 0.12))
        box_rect = [box_padding, box_top, width - box_padding, box_bottom]

        # Create DARK overlay for MAXIMUM text contrast (semi-transparent background)
        overlay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle(box_rect, fill=(0, 0, 0, 200))  # Very dark, 78% opacity
        canvas.paste(overlay, (0, 0), overlay)

        # Redraw on canvas after overlay
        draw = ImageDraw.Draw(canvas)

        # 4. "Happy New Year 2026" - First line (Supporting text)
        text_ny = "Happy New Year 2026"
        text_ny_pos = (width // 2, text_block_start)
        ImageComposer._draw_centered_text_with_outline(
            draw, text_ny_pos, text_ny, font_large, "gold", "black", outline_width=6
        )
        logger.info(f"'Happy New Year 2026' placed at: {text_ny_pos}")

        # 5. "50% DISCOUNT" - PRIMARY FOCUS (HUGE, DOMINANT)
        text_discount = "50% DISCOUNT"  # All caps for emphasis
        text_discount_pos = (width // 2, text_block_start + line_spacing)
        ImageComposer._draw_centered_text_with_outline(
            draw, text_discount_pos, text_discount, font_discount, "yellow", "black", outline_width=7
        )
        logger.info(f"'50% DISCOUNT' placed at: {text_discount_pos} (PRIMARY FOCUS)")

        # 6. "All Services & Products" - Supporting detail
        text_services = "All Services & Products"
        text_services_pos = (width // 2, text_block_start + (line_spacing * 2))
        ImageComposer._draw_centered_text_with_outline(
            draw, text_services_pos, text_services, font_medium, "white", "black", outline_width=5
        )
        logger.info(f"'All Services & Products' placed at: {text_services_pos}")

        logger.info("✓ All elements composed with NO OVERLAP - Clean, structured layout")
        return canvas

    @staticmethod
    def _resize_maintain_aspect(
        image: Image.Image,
        max_width: int,
        max_height: int
    ) -> Image.Image:
        """Resize image maintaining aspect ratio."""
        ratio = min(max_width / image.width, max_height / image.height)
        new_size = (int(image.width * ratio), int(image.height * ratio))
        return image.resize(new_size, Image.Resampling.LANCZOS)

    @staticmethod
    def _draw_text_with_outline(
        draw: ImageDraw.ImageDraw,
        position: Tuple[int, int],
        text: str,
        font: ImageFont.FreeTypeFont,
        fill: str,
        outline: str,
        outline_width: int = 2
    ):
        """Draw text with outline for better visibility."""
        x, y = position
        # Draw outline
        for adj_x in range(-outline_width, outline_width + 1):
            for adj_y in range(-outline_width, outline_width + 1):
                draw.text((x + adj_x, y + adj_y), text, font=font, fill=outline)
        # Draw text
        draw.text(position, text, font=font, fill=fill)

    @staticmethod
    def _draw_centered_text_with_outline(
        draw: ImageDraw.ImageDraw,
        position: Tuple[int, int],
        text: str,
        font: ImageFont.FreeTypeFont,
        fill: str,
        outline: str,
        outline_width: int = 3
    ):
        """Draw centered text with outline."""
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = position[0] - text_width // 2
        y = position[1] - text_height // 2
        ImageComposer._draw_text_with_outline(
            draw, (x, y), text, font, fill, outline, outline_width
        )


class OCRValidator:
    """
    OCR validation service using GPT-4o-mini Vision.
    """

    def __init__(self, client: AsyncOpenAI):
        """
        Initialize OCR validator.

        Args:
            client: AsyncOpenAI client instance
        """
        self.client = client

    async def validate_image(self, image: Image.Image) -> OCRResult:
        """
        Validate image text accuracy using GPT-4o-mini Vision.

        Args:
            image: PIL Image to validate

        Returns:
            OCRResult: Validation result

        Raises:
            ValidationError: If validation API fails
        """
        try:
            logger.info("Starting OCR validation with GPT-4o-mini Vision")

            # Convert image to base64
            buffered = io.BytesIO()
            image.save(buffered, format="PNG")
            image_b64 = base64.b64encode(buffered.getvalue()).decode()

            # Call GPT-4o-mini Vision
            response = await self.client.chat.completions.create(
                model=settings.OCR_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": OCR_VALIDATION_PROMPT},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_b64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500
            )

            response_text = response.choices[0].message.content
            logger.info(f"OCR response: {response_text[:200]}...")

            # Parse response into OCRResult
            result = parse_ocr_response(response_text)
            return result

        except Exception as e:
            logger.error(f"OCR validation error: {e}")
            raise ValidationError(f"OCR validation failed: {str(e)}")

    async def validate_with_retry(
        self,
        image: Image.Image,
        max_retries: int = 3
    ) -> Tuple[bool, OCRResult]:
        """
        Validate image with retry logic.

        Args:
            image: PIL Image to validate
            max_retries: Maximum validation attempts

        Returns:
            Tuple[bool, OCRResult]: (is_valid, result)
        """
        for attempt in range(max_retries):
            logger.info(f"OCR validation attempt {attempt + 1}/{max_retries}")
            result = await self.validate_image(image)

            if result.is_valid:
                logger.info("OCR validation PASSED")
                return True, result

            logger.warning(f"OCR validation FAILED: {result.error_message}")

        return False, result
