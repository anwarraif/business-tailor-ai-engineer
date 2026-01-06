"""
Image Composition Service
Handles precise image composition and text overlay to ensure accuracy
"""

import logging
import os
import io
import aiohttp
from typing import Dict, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class ImageCompositionService:
    """
    Service for composing the final promotional image

    This service ensures:
    1. Text Accuracy: All text is rendered programmatically with exact strings
    2. Layout Consistency: Precise positioning of all elements
    3. Professional Quality: High-quality image processing and composition

    Architecture:
    - Background layer (AI-generated)
    - Product image layer (centered)
    - Logo layer (top-right)
    - Text layers (programmatically rendered)
    """

    # Exact text strings to ensure accuracy (no typos possible)
    TEXT_HAPPY_NEW_YEAR = "Happy New Year 2026"
    TEXT_DISCOUNT = "50% Discount"
    TEXT_ALL_PRODUCTS = "All Services / Products"

    def __init__(self):
        """Initialize composition service and load fonts"""
        self.fonts = self._load_fonts()

    def _load_fonts(self) -> Dict[str, ImageFont.FreeTypeFont]:
        """
        Load fonts for text rendering

        Returns:
            Dictionary of fonts for different text elements
        """
        fonts = {}

        try:
            # Try to load custom font if specified
            if settings.FONT_PATH and os.path.exists(settings.FONT_PATH):
                font_path = settings.FONT_PATH
            else:
                # Use PIL's default font or try common system fonts
                font_path = self._find_system_font()

            # Load different font sizes for different text elements
            fonts['title'] = ImageFont.truetype(font_path, settings.TITLE_FONT_SIZE)
            fonts['discount'] = ImageFont.truetype(font_path, settings.DISCOUNT_FONT_SIZE)
            fonts['subtitle'] = ImageFont.truetype(font_path, settings.SUBTITLE_FONT_SIZE)
            fonts['business'] = ImageFont.truetype(font_path, settings.BUSINESS_NAME_FONT_SIZE)

            logger.info(f"Loaded fonts from: {font_path}")

        except Exception as e:
            logger.warning(f"Could not load custom font: {e}. Using default font.")
            # Fallback to default font
            fonts['title'] = ImageFont.load_default()
            fonts['discount'] = ImageFont.load_default()
            fonts['subtitle'] = ImageFont.load_default()
            fonts['business'] = ImageFont.load_default()

        return fonts

    def _find_system_font(self) -> str:
        """
        Find a suitable system font

        Returns:
            Path to a system font
        """
        # Common font paths on different systems
        font_paths = [
            # Windows
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/calibri.ttf",
            # Linux
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            # macOS
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf"
        ]

        for font_path in font_paths:
            if os.path.exists(font_path):
                return font_path

        # If no font found, return empty string to use default
        logger.warning("No system font found, will use PIL default")
        return ""

    async def compose_image(
        self,
        background_path: str,
        business_name: str,
        logo_url: str,
        product_url: str,
        target_dimensions: Dict[str, int],
        generation_id: str
    ) -> str:
        """
        Compose the final promotional image

        Args:
            background_path: Path to generated background
            business_name: Name of the business
            logo_url: URL to business logo
            product_url: URL to product image
            target_dimensions: Target width and height
            generation_id: Unique ID for this generation

        Returns:
            Path to final composed image

        Raises:
            Exception: If composition fails
        """
        logger.info(f"[{generation_id}] Starting image composition")

        try:
            # Load background image
            background = Image.open(background_path).convert("RGBA")

            # Resize background to target dimensions
            background = background.resize(
                (target_dimensions['width'], target_dimensions['height']),
                Image.Resampling.LANCZOS
            )

            logger.info(f"[{generation_id}] Background resized to {background.size}")

            # Download and process logo
            logo = await self._download_and_process_image(
                url=logo_url,
                max_size=settings.LOGO_SIZE,
                generation_id=generation_id,
                image_type="logo"
            )

            # Download and process product image
            product = await self._download_and_process_image(
                url=product_url,
                max_size=settings.PRODUCT_MAX_SIZE,
                generation_id=generation_id,
                image_type="product"
            )

            # Create composition
            final_image = self._composite_all_layers(
                background=background,
                logo=logo,
                product=product,
                business_name=business_name,
                generation_id=generation_id
            )

            # Save final image
            output_path = self._save_final_image(final_image, generation_id)

            return output_path

        except Exception as e:
            logger.error(f"[{generation_id}] Composition failed: {str(e)}", exc_info=True)
            raise Exception(f"Failed to compose image: {str(e)}")

    async def _download_and_process_image(
        self,
        url: str,
        max_size: Tuple[int, int],
        generation_id: str,
        image_type: str
    ) -> Image.Image:
        """
        Download and process an image from URL

        Args:
            url: Image URL
            max_size: Maximum dimensions (width, height)
            generation_id: Generation ID for logging
            image_type: Type of image (logo/product)

        Returns:
            Processed PIL Image

        Raises:
            Exception: If download or processing fails
        """
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        raise Exception(f"Failed to download {image_type}: HTTP {response.status}")

                    image_data = await response.read()
                    image = Image.open(io.BytesIO(image_data)).convert("RGBA")

            # Resize to fit max_size while maintaining aspect ratio
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

            logger.info(f"[{generation_id}] {image_type.capitalize()} processed: {image.size}")
            return image

        except Exception as e:
            logger.error(f"[{generation_id}] Failed to process {image_type}: {str(e)}")
            raise Exception(f"Failed to download/process {image_type}: {str(e)}")

    def _composite_all_layers(
        self,
        background: Image.Image,
        logo: Image.Image,
        product: Image.Image,
        business_name: str,
        generation_id: str
    ) -> Image.Image:
        """
        Composite all layers into final image

        Layer order (bottom to top):
        1. Background
        2. Product (centered)
        3. Logo (top-right)
        4. Business name text (top-left)
        5. Promotional text (Happy New Year, Discount, etc.)

        Args:
            background: Background image
            logo: Business logo
            product: Product image
            business_name: Business name text
            generation_id: Generation ID

        Returns:
            Final composed image
        """
        canvas = background.copy()
        width, height = canvas.size

        logger.info(f"[{generation_id}] Canvas size: {width}x{height}")

        # Layer 1: Background (already loaded)

        # Layer 2: Product image (centered)
        product_x = (width - product.width) // 2
        product_y = (height - product.height) // 2
        canvas.paste(product, (product_x, product_y), product)
        logger.info(f"[{generation_id}] Product placed at ({product_x}, {product_y})")

        # Layer 3: Logo (top-right corner)
        logo_x = width - logo.width - settings.LOGO_PADDING
        logo_y = settings.LOGO_PADDING
        canvas.paste(logo, (logo_x, logo_y), logo)
        logger.info(f"[{generation_id}] Logo placed at ({logo_x}, {logo_y})")

        # Layer 4 & 5: Text overlays
        canvas = self._add_text_overlays(canvas, business_name, generation_id)

        return canvas

    def _add_text_overlays(
        self,
        canvas: Image.Image,
        business_name: str,
        generation_id: str
    ) -> Image.Image:
        """
        Add all text overlays to the image

        Text elements:
        1. Business name (top-left)
        2. "Happy New Year 2026" (upper section)
        3. "50% Discount" (middle section, prominent)
        4. "All Services / Products" (below discount)

        All text is rendered programmatically to ensure 100% accuracy.

        Args:
            canvas: Image to draw on
            business_name: Business name
            generation_id: Generation ID

        Returns:
            Image with text overlays
        """
        draw = ImageDraw.Draw(canvas)
        width, height = canvas.size

        # Define text color with shadow for better readability
        text_color = (255, 255, 255)  # White
        shadow_color = (0, 0, 0)  # Black
        discount_color = (255, 215, 0)  # Gold

        # 1. Business name (top-left)
        business_x = settings.LOGO_PADDING
        business_y = settings.LOGO_PADDING
        self._draw_text_with_shadow(
            draw=draw,
            text=business_name,
            position=(business_x, business_y),
            font=self.fonts['business'],
            fill=text_color,
            shadow_color=shadow_color
        )
        logger.info(f"[{generation_id}] Business name placed: '{business_name}'")

        # 2. "Happy New Year 2026" (upper section, cleaner spacing)
        title_y = int(height * 0.12)  # 12% from top (moved up slightly)
        self._draw_centered_text_with_shadow(
            draw=draw,
            text=self.TEXT_HAPPY_NEW_YEAR,
            y_position=title_y,
            canvas_width=width,
            font=self.fonts['title'],
            fill=text_color,
            shadow_color=shadow_color
        )
        logger.info(f"[{generation_id}] Title placed: '{self.TEXT_HAPPY_NEW_YEAR}'")

        # 3. "50% Discount" (lower section, more prominent spacing)
        discount_y = int(height * 0.72)  # 72% from top (moved down for better balance)
        self._draw_centered_text_with_shadow(
            draw=draw,
            text=self.TEXT_DISCOUNT,
            y_position=discount_y,
            canvas_width=width,
            font=self.fonts['discount'],
            fill=discount_color,
            shadow_color=shadow_color,
            shadow_offset=4
        )
        logger.info(f"[{generation_id}] Discount placed: '{self.TEXT_DISCOUNT}'")

        # 4. "All Services / Products" (below discount with better spacing)
        subtitle_y = discount_y + settings.DISCOUNT_FONT_SIZE + 30  # Increased spacing from 20 to 30
        self._draw_centered_text_with_shadow(
            draw=draw,
            text=self.TEXT_ALL_PRODUCTS,
            y_position=subtitle_y,
            canvas_width=width,
            font=self.fonts['subtitle'],
            fill=text_color,
            shadow_color=shadow_color
        )
        logger.info(f"[{generation_id}] Subtitle placed: '{self.TEXT_ALL_PRODUCTS}'")

        return canvas

    def _draw_text_with_shadow(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        position: Tuple[int, int],
        font: ImageFont.FreeTypeFont,
        fill: Tuple[int, int, int],
        shadow_color: Tuple[int, int, int],
        shadow_offset: int = 2
    ):
        """
        Draw text with shadow for better readability

        Args:
            draw: ImageDraw object
            text: Text to draw
            position: (x, y) position
            font: Font to use
            fill: Text color
            shadow_color: Shadow color
            shadow_offset: Shadow offset in pixels
        """
        x, y = position

        # Draw shadow
        draw.text(
            (x + shadow_offset, y + shadow_offset),
            text,
            font=font,
            fill=shadow_color
        )

        # Draw text
        draw.text(
            (x, y),
            text,
            font=font,
            fill=fill
        )

    def _draw_centered_text_with_shadow(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        y_position: int,
        canvas_width: int,
        font: ImageFont.FreeTypeFont,
        fill: Tuple[int, int, int],
        shadow_color: Tuple[int, int, int],
        shadow_offset: int = 2
    ):
        """
        Draw centered text with shadow

        Args:
            draw: ImageDraw object
            text: Text to draw
            y_position: Y position
            canvas_width: Canvas width for centering
            font: Font to use
            fill: Text color
            shadow_color: Shadow color
            shadow_offset: Shadow offset in pixels
        """
        # Get text bounding box to calculate width
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]

        # Calculate centered x position
        x = (canvas_width - text_width) // 2

        # Draw with shadow
        self._draw_text_with_shadow(
            draw=draw,
            text=text,
            position=(x, y_position),
            font=font,
            fill=fill,
            shadow_color=shadow_color,
            shadow_offset=shadow_offset
        )

    def _save_final_image(self, image: Image.Image, generation_id: str) -> str:
        """
        Save the final composed image

        Args:
            image: Final image
            generation_id: Generation ID

        Returns:
            Path to saved image
        """
        output_dir = os.path.join(settings.OUTPUT_DIR, "final")
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, f"promo-2026-{generation_id}.png")

        # Convert RGBA to RGB for PNG without transparency issues
        if image.mode == 'RGBA':
            # Create white background
            rgb_image = Image.new('RGB', image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[3])  # Use alpha channel as mask
            rgb_image.save(output_path, 'PNG', quality=95, optimize=True)
        else:
            image.save(output_path, 'PNG', quality=95, optimize=True)

        logger.info(f"[{generation_id}] Final image saved: {output_path}")
        return output_path
