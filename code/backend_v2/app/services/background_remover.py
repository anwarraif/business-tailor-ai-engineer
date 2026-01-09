"""
Background removal service using rembg for clean object extraction.
This ensures logo and product images have clean transparent backgrounds.
"""

import io
import logging
from PIL import Image

# Lazy import to avoid loading heavy model at startup
_remover = None

logger = logging.getLogger("ai_image_service")


def _get_remover():
    """
    Lazy load rembg session to avoid loading model at startup.
    Model is loaded only when first needed.
    """
    global _remover
    if _remover is None:
        from rembg import remove
        _remover = remove
        logger.info("rembg background remover loaded")
    return _remover


class BackgroundRemover:
    """
    Service for removing backgrounds from images to extract clean objects.
    Uses rembg (AI-based background removal) for high-quality results.
    """

    @staticmethod
    def remove_background(image: Image.Image, alpha_matting: bool = True) -> Image.Image:
        """
        Remove background from image, returning clean object with transparency.

        Args:
            image: Input image (can have any background)
            alpha_matting: Use alpha matting for smoother edges (default: True)

        Returns:
            PIL.Image.Image: Image with transparent background (RGBA mode)

        Raises:
            Exception: If background removal fails
        """
        try:
            logger.info(f"Removing background from image: {image.size}, mode: {image.mode}")

            # Convert to bytes
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)

            # Remove background using rembg
            remove_fn = _get_remover()
            output_bytes = remove_fn(
                img_byte_arr.getvalue(),
                alpha_matting=alpha_matting,
                alpha_matting_foreground_threshold=240,
                alpha_matting_background_threshold=10,
                alpha_matting_erode_size=10
            )

            # Load result
            result = Image.open(io.BytesIO(output_bytes))

            # Ensure RGBA mode
            if result.mode != 'RGBA':
                result = result.convert('RGBA')

            logger.info(f"✓ Background removed successfully: {result.size}, mode: {result.mode}")
            return result

        except Exception as e:
            logger.error(f"Background removal failed: {str(e)}")
            logger.warning("Falling back to original image")
            # Fallback: return original image in RGBA mode
            if image.mode != 'RGBA':
                return image.convert('RGBA')
            return image

    @staticmethod
    def remove_background_simple(image: Image.Image) -> Image.Image:
        """
        Remove background with simpler/faster settings (no alpha matting).
        Use this for faster processing when edge quality is less critical.

        Args:
            image: Input image

        Returns:
            PIL.Image.Image: Image with transparent background (RGBA mode)
        """
        try:
            logger.info(f"Removing background (simple mode): {image.size}")

            # Convert to bytes
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)

            # Remove background (simple mode)
            remove_fn = _get_remover()
            output_bytes = remove_fn(img_byte_arr.getvalue(), alpha_matting=False)

            # Load result
            result = Image.open(io.BytesIO(output_bytes))

            # Ensure RGBA mode
            if result.mode != 'RGBA':
                result = result.convert('RGBA')

            logger.info(f"✓ Background removed (simple): {result.size}")
            return result

        except Exception as e:
            logger.error(f"Background removal failed: {str(e)}")
            # Fallback
            if image.mode != 'RGBA':
                return image.convert('RGBA')
            return image

    @staticmethod
    def trim_transparent_edges(image: Image.Image, padding: int = 0) -> Image.Image:
        """
        Trim transparent edges from image and optionally add padding.
        Useful after background removal to get tight crop around object.

        Args:
            image: Input image with transparency (RGBA)
            padding: Padding pixels to add around cropped object (default: 0)

        Returns:
            PIL.Image.Image: Trimmed image with optional padding
        """
        try:
            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            # Get bounding box of non-transparent pixels
            bbox = image.getbbox()

            if bbox:
                # Crop to bounding box
                cropped = image.crop(bbox)

                # Add padding if requested
                if padding > 0:
                    # Create new image with padding
                    new_width = cropped.width + (padding * 2)
                    new_height = cropped.height + (padding * 2)
                    padded = Image.new('RGBA', (new_width, new_height), (0, 0, 0, 0))
                    padded.paste(cropped, (padding, padding))
                    logger.info(f"✓ Trimmed with {padding}px padding: {padded.size}")
                    return padded

                logger.info(f"✓ Trimmed transparent edges: {cropped.size}")
                return cropped
            else:
                logger.warning("No non-transparent pixels found, returning original")
                return image

        except Exception as e:
            logger.error(f"Trim failed: {str(e)}")
            return image
