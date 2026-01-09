"""
Pydantic models for API request and response.
"""

from typing import Literal, Optional, Dict
from pydantic import BaseModel, Field, HttpUrl


class PromoRequest(BaseModel):
    """
    Request model for promotional image generation.

    Attributes:
        business_name: Name of the business (displayed top-left)
        logo_url: URL to download business logo (placed top-right)
        product_image_url: URL to download product image (placed center)
        aspect_ratio: Image aspect ratio (e.g., "9:16", "1:1", "4:3")
        return_layers: If True, return separate layer images; if False, return only final composed image
    """

    business_name: str = Field(
        ...,
        description="Business name to display",
        min_length=1,
        max_length=100,
        examples=["Coffee House"]
    )
    logo_url: HttpUrl = Field(
        ...,
        description="URL to business logo image",
        examples=["https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg"]
    )
    product_image_url: HttpUrl = Field(
        ...,
        description="URL to product image",
        examples=["https://insanelygoodrecipes.com/wp-content/uploads/2020/07/Cup-Of-Creamy-Coffee.png"]
    )
    aspect_ratio: str = Field(
        ...,
        description="Image aspect ratio",
        pattern=r"^\d+:\d+$",
        examples=["9:16", "1:1", "4:3", "16:9"]
    )
    return_layers: bool = Field(
        default=False,
        description="Return separate layer images (background, text overlay, final) if True"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "business_name": "Coffee House",
                "logo_url": "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg",
                "product_image_url": "https://insanelygoodrecipes.com/wp-content/uploads/2020/07/Cup-Of-Creamy-Coffee.png",
                "aspect_ratio": "9:16",
                "return_layers": False
            }
        }


class PromoResponse(BaseModel):
    """
    Response model for successful image generation.

    Attributes:
        image_url: URL to the final composed promotional image (always present)
        image_urls: Dictionary of layer URLs (only present if return_layers=True)
        status: Generation status ("success")
    """

    image_url: Optional[str] = Field(
        default=None,
        description="URL to final composed image (when return_layers=False)",
        examples=["http://localhost:8001/static/generated/abc123.png"]
    )
    image_urls: Optional[Dict[str, str]] = Field(
        default=None,
        description="URLs to layer images (when return_layers=True)"
    )
    status: Literal["success"] = Field(
        default="success",
        description="Generation status"
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "image_url": "http://localhost:8001/static/generated/abc123.png",
                    "status": "success"
                },
                {
                    "image_urls": {
                        "background_image_url": "http://localhost:8001/static/generated/background-abc123.png",
                        "product_overlay_url": "http://localhost:8001/static/generated/product-abc123.png",
                        "text_overlay_url": "http://localhost:8001/static/generated/text-abc123.png",
                        "final_image_url": "http://localhost:8001/static/generated/final-abc123.png"
                    },
                    "status": "success"
                }
            ]
        }


class ErrorResponse(BaseModel):
    """
    Error response model.

    Attributes:
        detail: Error message
        status: Error status ("error")
    """

    detail: str = Field(..., description="Error message")
    status: Literal["error"] = Field(default="error", description="Error status")
