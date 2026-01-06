"""
Application configuration
"""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # OpenAI Configuration
    OPENAI_API_KEY: str
    DALLE_MODEL: str = "dall-e-3"
    DALLE_QUALITY: str = "hd"  # "standard" or "hd"

    # Image Configuration
    OUTPUT_DIR: str = "generated_images"
    BASE_URL: str = "http://localhost:8080"

    # Security Configuration
    API_KEY: Optional[str] = None  # Set to enable API key authentication
    ENABLE_RATE_LIMITING: bool = True
    RATE_LIMIT_PER_MINUTE: int = 10  # Max requests per minute per IP
    RATE_LIMIT_PER_DAY: int = 100  # Max requests per day per IP

    # DALL-E 3 size constraints
    # DALL-E 3 only supports: 1024x1024, 1792x1024, 1024x1792
    DALLE_DEFAULT_SIZE: str = "1024x1792"  # Default for 9:16

    # Font settings for text overlay
    FONT_PATH: Optional[str] = None  # Will use default if None
    TITLE_FONT_SIZE: int = 80
    DISCOUNT_FONT_SIZE: int = 120
    SUBTITLE_FONT_SIZE: int = 50
    BUSINESS_NAME_FONT_SIZE: int = 60

    # Layout settings
    LOGO_SIZE: tuple = (150, 150)  # Width, Height for logo
    LOGO_PADDING: int = 30  # Padding from edge
    PRODUCT_MAX_SIZE: tuple = (600, 600)  # Max dimensions for product image

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
