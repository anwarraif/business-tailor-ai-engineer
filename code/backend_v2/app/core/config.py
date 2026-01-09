"""
Configuration module using Pydantic Settings.
Loads environment variables with validation.
"""

from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Attributes:
        OPENAI_API_KEY: OpenAI API key for DALL-E 3 and GPT-4o-mini Vision
        HOST: Server host address
        PORT: Server port
        STATIC_DIR: Directory for storing generated images
        STATIC_URL_PATH: URL path for serving static files
        MAX_RETRIES: Maximum retries for image generation with OCR validation
        RATE_LIMIT_PER_MINUTE: Rate limit for API requests
        LOG_LEVEL: Logging level
        CORS_ORIGINS: Allowed CORS origins (comma-separated)
    """

    # OpenAI Configuration
    OPENAI_API_KEY: str = Field(..., description="OpenAI API key")

    # Server Configuration
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8001, description="Server port")

    # Static Files Configuration
    STATIC_DIR: str = Field(default="static/generated", description="Generated images directory")
    STATIC_URL_PATH: str = Field(default="/static", description="Static URL path")

    # Image Generation Configuration
    MAX_RETRIES: int = Field(default=3, description="Max OCR validation retries")
    DALLE_MODEL: str = Field(default="dall-e-3", description="DALL-E model version")
    DALLE_QUALITY: str = Field(default="hd", description="Image quality: standard or hd")
    OCR_MODEL: str = Field(default="gpt-4o-mini", description="OCR validation model")

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=10, description="API rate limit")

    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")

    # CORS
    CORS_ORIGINS: str = Field(default="*", description="Allowed CORS origins (comma-separated)")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins string into list."""
        if self.CORS_ORIGINS == "*":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


# Global settings instance
settings = Settings()
