"""
Image processor service for downloading and saving images.
"""

import uuid
import aiohttp
import io
from pathlib import Path
from typing import Optional
from PIL import Image
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import DownloadError, StorageError


class ImageDownloader:
    """
    Service for downloading images from URLs.
    """

    @staticmethod
    async def download_image(url: str, timeout: int = 30) -> Image.Image:
        """
        Download image from URL and return PIL Image.

        Args:
            url: Image URL to download
            timeout: Request timeout in seconds

        Returns:
            PIL.Image.Image: Downloaded image

        Raises:
            DownloadError: If download fails
        """
        logger.info(f"Downloading image from: {url}")

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    url,
                    timeout=aiohttp.ClientTimeout(total=timeout),
                    headers={"User-Agent": "Mozilla/5.0"}
                ) as response:
                    if response.status != 200:
                        raise DownloadError(
                            f"Failed to download image. Status: {response.status}"
                        )

                    content = await response.read()
                    image = Image.open(io.BytesIO(content))

                    # Convert RGBA to RGB if necessary
                    if image.mode == "RGBA":
                        rgb_image = Image.new("RGB", image.size, (255, 255, 255))
                        rgb_image.paste(image, mask=image.split()[3])
                        image = rgb_image

                    logger.info(f"Image downloaded successfully: {image.size} {image.mode}")
                    return image

        except aiohttp.ClientError as e:
            logger.error(f"Network error downloading image: {e}")
            raise DownloadError(f"Network error: {str(e)}")
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            raise DownloadError(f"Download failed: {str(e)}")


class ImageSaver:
    """
    Service for saving images to local storage.
    """

    @staticmethod
    def save_image(image: Image.Image, filename: Optional[str] = None) -> str:
        """
        Save PIL Image to static directory and return filename.

        Args:
            image: PIL Image to save
            filename: Optional filename (generates UUID if not provided)

        Returns:
            str: Filename of saved image (without path)

        Raises:
            StorageError: If save fails
        """
        try:
            # Generate filename if not provided
            if filename is None:
                filename = f"{uuid.uuid4()}.png"
            elif not filename.endswith(".png"):
                filename = f"{filename}.png"

            # Create static directory if not exists
            static_path = Path(settings.STATIC_DIR)
            static_path.mkdir(parents=True, exist_ok=True)

            # Full file path
            file_path = static_path / filename

            # Save image as PNG
            image.save(file_path, format="PNG", optimize=True)

            logger.info(f"Image saved to: {file_path}")
            return filename

        except Exception as e:
            logger.error(f"Error saving image: {e}")
            raise StorageError(f"Failed to save image: {str(e)}")

    @staticmethod
    def get_image_url(filename: str, host: str = "localhost", port: int = 8001) -> str:
        """
        Generate full URL for saved image.
        Always uses 'localhost' for better accessibility.

        Args:
            filename: Image filename
            host: Server host (default: localhost)
            port: Server port (default: 8001)

        Returns:
            str: Full image URL with localhost
        """
        # Always use localhost instead of Docker IP or remote IP
        return f"http://localhost:{port}{settings.STATIC_URL_PATH}/generated/{filename}"


class ImageAnalyzer:
    """
    Service for analyzing image properties.
    """

    @staticmethod
    def analyze_image(image: Image.Image) -> dict:
        """
        Analyze image and extract descriptive properties.

        Args:
            image: PIL Image to analyze

        Returns:
            dict: Image properties (size, dominant_colors, has_transparency, etc.)
        """
        width, height = image.size
        mode = image.mode

        # Get dominant colors (simplified)
        image_small = image.resize((50, 50))
        pixels = list(image_small.getdata())

        # Basic description
        description = {
            "width": width,
            "height": height,
            "mode": mode,
            "aspect_ratio": f"{width}:{height}",
            "size_description": ImageAnalyzer._get_size_description(width, height)
        }

        logger.debug(f"Image analysis: {description}")
        return description

    @staticmethod
    def _get_size_description(width: int, height: int) -> str:
        """Get human-readable size description."""
        if width > height:
            return "landscape"
        elif height > width:
            return "portrait"
        else:
            return "square"
