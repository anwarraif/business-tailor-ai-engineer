"""
Image Composition Service
Handles precise image composition and text overlay to ensure accuracy
"""

import logging
import os
import io
import aiohttp
from typing import Dict, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from pathlib import Path
from rembg import remove
import numpy as np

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

    def _remove_background(
        self,
        image: Image.Image,
        generation_id: str,
        image_type: str
    ) -> Image.Image:
        """
        Remove background from image to extract object only

        Args:
            image: Source image
            generation_id: Generation ID for logging
            image_type: Type of image (logo/product)

        Returns:
            Image with background removed (transparent)
        """
        try:
            logger.info(f"[{generation_id}] Removing background from {image_type}...")

            # Convert to RGB for rembg
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Remove background
            output = remove(image)

            logger.info(f"[{generation_id}] Background removed from {image_type}")
            return output

        except Exception as e:
            logger.warning(f"[{generation_id}] Background removal failed for {image_type}: {str(e)}, using original")
            return image.convert('RGBA')

    async def _download_and_process_image(
        self,
        url: str,
        max_size: Tuple[int, int],
        generation_id: str,
        image_type: str
    ) -> Image.Image:
        """
        Download and process an image from URL with background removal

        Args:
            url: Image URL
            max_size: Maximum dimensions (width, height)
            generation_id: Generation ID for logging
            image_type: Type of image (logo/product)

        Returns:
            Processed PIL Image with background removed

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

            logger.info(f"[{generation_id}] {image_type.capitalize()} downloaded: {image.size}")

            # Remove background to extract object only
            image = self._remove_background(image, generation_id, image_type)

            # Resize to fit max_size while maintaining aspect ratio
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

            logger.info(f"[{generation_id}] {image_type.capitalize()} processed: {image.size}")
            return image

        except Exception as e:
            logger.error(f"[{generation_id}] Failed to process {image_type}: {str(e)}")
            raise Exception(f"Failed to download/process {image_type}: {str(e)}")

    def _add_shadow_and_glow(
        self,
        image: Image.Image,
        shadow_radius: int = 10,
        glow_radius: int = 5
    ) -> Image.Image:
        """
        Add shadow and glow effect to an image for depth and blending

        Args:
            image: Source image (RGBA)
            shadow_radius: Shadow blur radius
            glow_radius: Glow blur radius

        Returns:
            Image with shadow/glow effect
        """
        # Use the larger radius to determine final size
        max_radius = max(shadow_radius, glow_radius)
        padding = max_radius * 4

        # Create result canvas with uniform size
        result_size = (image.width + padding, image.height + padding)
        result = Image.new('RGBA', result_size, (0, 0, 0, 0))

        # Create shadow layer
        shadow = Image.new('RGBA', result_size, (0, 0, 0, 0))
        shadow_mask = Image.new('RGBA', image.size, (0, 0, 0, 180))
        shadow_mask.putalpha(image.split()[3])  # Use original alpha

        # Paste shadow with offset and blur
        shadow_offset = max_radius * 2 + 5
        shadow.paste(shadow_mask, (shadow_offset, shadow_offset), shadow_mask)
        shadow = shadow.filter(ImageFilter.GaussianBlur(shadow_radius))

        # Create glow layer
        glow = Image.new('RGBA', result_size, (0, 0, 0, 0))
        glow_mask = Image.new('RGBA', image.size, (255, 255, 255, 100))
        glow_mask.putalpha(image.split()[3])

        glow_offset = max_radius * 2
        glow.paste(glow_mask, (glow_offset, glow_offset), glow_mask)
        glow = glow.filter(ImageFilter.GaussianBlur(glow_radius))

        # Composite: shadow + glow + original image
        result = Image.alpha_composite(result, shadow)
        result = Image.alpha_composite(result, glow)

        # Paste original image on top
        image_offset = max_radius * 2
        result.paste(image, (image_offset, image_offset), image)

        return result

    def _apply_soft_edges(
        self,
        image: Image.Image,
        feather_amount: int = 3
    ) -> Image.Image:
        """
        Apply soft edges (feathering) to image for natural blending

        Args:
            image: Source image (RGBA)
            feather_amount: Blur amount for edges

        Returns:
            Image with soft edges
        """
        # Make a copy to avoid modifying original
        result = image.copy()

        # Extract alpha channel
        alpha = result.split()[3]

        # Apply slight blur to alpha for soft edges
        alpha = alpha.filter(ImageFilter.GaussianBlur(feather_amount))

        # Put back softened alpha
        result.putalpha(alpha)

        return result

    def _composite_all_layers(
        self,
        background: Image.Image,
        logo: Image.Image,
        product: Image.Image,
        business_name: str,
        generation_id: str
    ) -> Image.Image:
        """
        Composite all layers into final image with ALL TEXT AT BOTTOM

        Layer order (bottom to top):
        1. Background (AI-generated)
        2. Semi-transparent color overlay (harmonization)
        3. Product at MIDDLE/TOP (20-55% zone) with shadow, glow, soft edges
        4. Logo at RIGHT TOP CORNER with shadow, glow, soft edges
        5. Marketing text in BOTTOM area (60-95%) with black backgrounds
           - "Happy New Year 2026" at 60%
           - "50% Discount" at 70% (MASSIVE 280px)
           - "All Services / Products" at 85%
        6. Business name at FOOTER (95%)

        Args:
            background: Background image
            logo: Business logo
            product: Product image
            business_name: Business name text
            generation_id: Generation ID

        Returns:
            Final composed image with ALL TEXT AT BOTTOM for maximum visibility
        """
        canvas = background.copy()
        width, height = canvas.size

        logger.info(f"[{generation_id}] Canvas size: {width}x{height}")

        # Layer 1: Background (already loaded)

        # Layer 2: Very subtle overlay for color harmonization (reduced opacity)
        overlay = Image.new('RGBA', (width, height), (0, 0, 0, 15))  # Very subtle, 15 alpha
        canvas = Image.alpha_composite(canvas, overlay)
        logger.info(f"[{generation_id}] Subtle color harmonization overlay applied")

        # Layer 3: Product image (DYNAMIC SMART POSITIONING)
        # Apply soft edges first
        product_processed = self._apply_soft_edges(product, feather_amount=3)

        # Add shadow and glow
        product_with_effects = self._add_shadow_and_glow(
            product_processed,
            shadow_radius=15,
            glow_radius=8
        )

        # GENERAL MARKETING LAYOUT: Product at MIDDLE/TOP area
        # Layout zones:
        # 0-15%: Logo area (RIGHT TOP CORNER)
        # 20-60%: PRODUCT SHOWCASE AREA (large middle area)
        # 65-95%: ALL MARKETING TEXT GROUPED (bottom area with black backgrounds)

        # Position product at MIDDLE/TOP showcase area
        product_x = (width - product_with_effects.width) // 2  # Center horizontally

        # Place product in MIDDLE area (20-60% zone) - larger area now
        # This ensures product doesn't interfere with grouped text at bottom
        middle_zone_start = int(height * 0.20)  # Start at 20% (after logo area)
        middle_zone_end = int(height * 0.60)    # End at 60% (before text group)
        available_space = middle_zone_end - middle_zone_start

        # Center product in middle showcase zone
        product_y = middle_zone_start + (available_space - product_with_effects.height) // 2

        # Boundary check
        product_y = max(middle_zone_start, min(product_y, middle_zone_end - product_with_effects.height))

        # Paste product
        canvas.paste(product_with_effects, (product_x, product_y), product_with_effects)
        logger.info(f"[{generation_id}] Product placed at MIDDLE SHOWCASE ({product_x}, {product_y}) - All text grouped at bottom")

        # Layer 4: Logo (RIGHT TOP CORNER - General marketing layout)
        # Apply soft edges
        logo_processed = self._apply_soft_edges(logo, feather_amount=2)

        # Add shadow and glow
        logo_with_effects = self._add_shadow_and_glow(
            logo_processed,
            shadow_radius=10,
            glow_radius=5
        )

        # Place logo at RIGHT TOP CORNER
        logo_x = width - logo_with_effects.width - settings.LOGO_PADDING  # Right corner with padding
        logo_y = settings.LOGO_PADDING  # Top corner with padding

        # Ensure logo stays within bounds
        logo_x = max(0, min(logo_x, width - logo_with_effects.width))
        logo_y = max(0, logo_y)

        canvas.paste(logo_with_effects, (logo_x, logo_y), logo_with_effects)
        logger.info(f"[{generation_id}] Logo placed at RIGHT TOP CORNER ({logo_x}, {logo_y}) - General marketing layout")

        # Layer 5 & 6: Text overlays
        canvas = self._add_text_overlays(canvas, business_name, generation_id)

        return canvas

    def _add_text_overlays(
        self,
        canvas: Image.Image,
        business_name: str,
        generation_id: str
    ) -> Image.Image:
        """
        GENERAL MARKETING LAYOUT with ALL TEXT GROUPED AT BOTTOM:

        Layout zones:
        - TOP (0-15%): Logo in RIGHT corner (handled separately)
        - MIDDLE (20-60%): Product showcase (handled separately)
        - BOTTOM (65-95%): ALL MARKETING TEXT GROUPED TOGETHER
          * Calculated from bottom up with tight spacing
          * All text with black backgrounds in one cohesive block

        Args:
            canvas: Image to draw on
            business_name: Business name
            generation_id: Generation ID

        Returns:
            Image with all marketing text GROUPED at BOTTOM for maximum visibility
        """
        draw = ImageDraw.Draw(canvas)
        width, height = canvas.size

        # Simple color scheme - white text with black backgrounds for visibility
        text_white = (255, 255, 255)
        shadow_black = (0, 0, 0)

        # Calculate text heights to group them together at the BOTTOM
        title_bbox = draw.textbbox((0, 0), self.TEXT_HAPPY_NEW_YEAR, font=self.fonts['title'])
        discount_bbox = draw.textbbox((0, 0), self.TEXT_DISCOUNT, font=self.fonts['discount'])
        subtitle_bbox = draw.textbbox((0, 0), self.TEXT_ALL_PRODUCTS, font=self.fonts['subtitle'])
        business_bbox = draw.textbbox((0, 0), business_name, font=self.fonts['business'])

        title_height = title_bbox[3] - title_bbox[1]
        discount_height = discount_bbox[3] - discount_bbox[1]
        subtitle_height = subtitle_bbox[3] - subtitle_bbox[1]
        business_height = business_bbox[3] - business_bbox[1]

        # Tight spacing between text elements
        text_spacing = 25  # Small gap between text blocks
        padding_vertical = 20  # Padding in background boxes

        # Calculate total height of all text blocks
        total_text_height = (
            title_height + (padding_vertical * 2) +
            text_spacing +
            discount_height + (padding_vertical * 2) +
            text_spacing +
            subtitle_height + (padding_vertical * 2) +
            text_spacing +
            business_height
        )

        # Start from bottom (95%) and work upwards
        bottom_margin = int(height * 0.95)

        # Position business name at very bottom
        business_y = bottom_margin - business_height
        business_width = business_bbox[2] - business_bbox[0]
        business_x = (width - business_width) // 2

        self._draw_text_with_shadow(
            draw=draw,
            text=business_name,
            position=(business_x, business_y),
            font=self.fonts['business'],
            fill=text_white,
            shadow_color=shadow_black,
            shadow_offset=2
        )

        # Position subtitle above business name
        subtitle_y = business_y - business_height - text_spacing - subtitle_height - (padding_vertical * 2)

        canvas = self._draw_text_with_strong_background(
            canvas=canvas,
            draw=draw,
            text=self.TEXT_ALL_PRODUCTS,
            y_position=subtitle_y,
            canvas_width=width,
            font=self.fonts['subtitle'],
            fill=text_white,
            shadow_color=shadow_black
        )
        draw = ImageDraw.Draw(canvas)

        # Position discount above subtitle
        discount_y = subtitle_y - subtitle_height - (padding_vertical * 2) - text_spacing - discount_height - (padding_vertical * 2)

        canvas = self._draw_text_with_strong_background(
            canvas=canvas,
            draw=draw,
            text=self.TEXT_DISCOUNT,
            y_position=discount_y,
            canvas_width=width,
            font=self.fonts['discount'],
            fill=text_white,
            shadow_color=shadow_black
        )
        draw = ImageDraw.Draw(canvas)

        # Position title above discount
        title_y = discount_y - discount_height - (padding_vertical * 2) - text_spacing - title_height - (padding_vertical * 2)

        canvas = self._draw_text_with_strong_background(
            canvas=canvas,
            draw=draw,
            text=self.TEXT_HAPPY_NEW_YEAR,
            y_position=title_y,
            canvas_width=width,
            font=self.fonts['title'],
            fill=text_white,
            shadow_color=shadow_black
        )
        draw = ImageDraw.Draw(canvas)

        logger.info(f"[{generation_id}] ALL TEXT GROUPED AT BOTTOM (starting at y={title_y}) - MAXIMUM TEXT VISIBILITY")

        return canvas

    def _draw_text_with_strong_background(
        self,
        canvas: Image.Image,
        draw: ImageDraw.ImageDraw,
        text: str,
        y_position: int,
        canvas_width: int,
        font: ImageFont.FreeTypeFont,
        fill: Tuple[int, int, int],
        shadow_color: Tuple[int, int, int]
    ) -> Image.Image:
        """
        Draw text with VERY STRONG semi-transparent black background for MAXIMUM VISIBILITY

        Args:
            canvas: Canvas image
            draw: ImageDraw object
            text: Text to draw
            y_position: Y position
            canvas_width: Canvas width for centering
            font: Font to use
            fill: Text color
            shadow_color: Shadow color

        Returns:
            Updated canvas
        """
        # Get text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Calculate centered x position
        x = (canvas_width - text_width) // 2

        # Create semi-transparent black background box
        padding_horizontal = 40
        padding_vertical = 20

        box_x1 = x - padding_horizontal
        box_y1 = y_position - padding_vertical
        box_x2 = x + text_width + padding_horizontal
        box_y2 = y_position + text_height + padding_vertical

        # Create overlay for background box
        overlay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)

        # Draw semi-transparent black box (180 alpha = ~70% opacity for strong visibility)
        overlay_draw.rectangle(
            [box_x1, box_y1, box_x2, box_y2],
            fill=(0, 0, 0, 180)
        )

        # Composite overlay onto canvas
        canvas = Image.alpha_composite(canvas, overlay)

        # Redraw on the updated canvas
        draw = ImageDraw.Draw(canvas)

        # Draw text with shadow on top of background
        self._draw_text_with_shadow(
            draw=draw,
            text=text,
            position=(x, y_position),
            font=font,
            fill=fill,
            shadow_color=shadow_color,
            shadow_offset=4
        )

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
        Draw text with VERY strong shadow and outline for maximum visibility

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

        # Draw VERY STRONG black shadow (multiple layers)
        for offset in range(8, 0, -1):
            shadow_alpha = 255 - (offset * 20)
            draw.text(
                (x + offset, y + offset),
                text,
                font=font,
                fill=(0, 0, 0, max(180, shadow_alpha))
            )

        # Draw THICK black outline (4px thickness)
        outline_range = 5
        for ox in range(-outline_range, outline_range + 1):
            for oy in range(-outline_range, outline_range + 1):
                if ox != 0 or oy != 0:
                    draw.text(
                        (x + ox, y + oy),
                        text,
                        font=font,
                        fill=(0, 0, 0, 255)  # Solid black outline
                    )

        # Draw white inner glow for extra pop
        for gx in range(-2, 3):
            for gy in range(-2, 3):
                if gx != 0 or gy != 0:
                    draw.text(
                        (x + gx, y + gy),
                        text,
                        font=font,
                        fill=(255, 255, 255, 100)
                    )

        # Draw main text (bright white)
        draw.text(
            (x, y),
            text,
            font=font,
            fill=fill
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
