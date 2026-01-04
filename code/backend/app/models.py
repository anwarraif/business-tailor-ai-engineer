"""
Pydantic models for request and response validation
"""

from pydantic import BaseModel, Field, HttpUrl, field_validator
from typing import Literal


class GeneratePromoImageRequest(BaseModel):
    """Request model for generating promotional images"""

    business_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Name of the business (1-100 characters)"
    )
    logo_url: HttpUrl = Field(
        ...,
        description="URL to the business logo image (must be a valid HTTP/HTTPS URL)"
    )
    product_image_url: HttpUrl = Field(
        ...,
        description="URL to the product image (must be a valid HTTP/HTTPS URL)"
    )
    aspect_ratio: str = Field(
        ...,
        description="Desired aspect ratio (e.g., '9:16', '1:1', '4:3', '16:9')"
    )

    @field_validator("aspect_ratio")
    @classmethod
    def validate_aspect_ratio(cls, v: str) -> str:
        """Validate aspect ratio format"""
        if ":" not in v:
            raise ValueError("Aspect ratio must be in format 'width:height' (e.g., '9:16')")

        try:
            parts = v.split(":")
            if len(parts) != 2:
                raise ValueError("Aspect ratio must have exactly two numbers separated by ':'")

            width, height = map(float, parts)
            if width <= 0 or height <= 0:
                raise ValueError("Aspect ratio dimensions must be positive numbers")

        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid aspect ratio format: {str(e)}")

        return v

    class Config:
        json_schema_extra = {
            "example": {
                "business_name": "Example Studio",
                "logo_url": "https://example.com/logo.png",
                "product_image_url": "https://example.com/product.png",
                "aspect_ratio": "9:16"
            }
        }


class GeneratePromoImageResponse(BaseModel):
    """Response model for generated promotional images"""

    image_url: str = Field(
        ...,
        description="URL to the generated promotional image"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "image_url": "http://localhost:8000/generated_images/final/promo-2026-abc123.png"
            }
        }
