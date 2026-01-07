"""
New Year 2026 Promotional Image Generator API
FastAPI application for generating promotional images using AI
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.models import GeneratePromoImageRequest, GeneratePromoImageResponse, ImageUrls
from app.services.image_generator import ImageGeneratorService
from app.config import settings
from app.security import (
    rate_limiter,
    verify_api_key,
    get_client_ip,
    content_moderator,
    api_key_header
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log")
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting New Year 2026 Promo Image Generator API")
    logger.info(f"Output directory: {settings.OUTPUT_DIR}")

    # Create output directory if it doesn't exist
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(settings.OUTPUT_DIR, "backgrounds"), exist_ok=True)
    os.makedirs(os.path.join(settings.OUTPUT_DIR, "final"), exist_ok=True)

    yield

    logger.info("Shutting down API")


app = FastAPI(
    title="New Year 2026 Promo Image Generator",
    description="AI-powered API for generating New Year 2026 promotional images",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory for serving generated images
app.mount(
    f"/{settings.OUTPUT_DIR}",
    StaticFiles(directory=settings.OUTPUT_DIR),
    name="generated_images"
)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "New Year 2026 Promo Image Generator",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "openai_key_configured": bool(settings.OPENAI_API_KEY),
        "output_dir": settings.OUTPUT_DIR,
        "output_dir_exists": os.path.exists(settings.OUTPUT_DIR)
    }


@app.post(
    "/api/generate-promo-image",
    response_model=GeneratePromoImageResponse,
    status_code=status.HTTP_200_OK
)
async def generate_promo_image(
    payload: GeneratePromoImageRequest,
    http_request: Request,
    api_key: str = Depends(api_key_header)
):
    """
    Generate a New Year 2026 promotional image

    This endpoint generates a promotional image with:
    - New Year 2026 theme background (AI-generated)
    - Business logo in top-right corner
    - Business name in top-left corner
    - Product image centered
    - Accurate text overlays: "Happy New Year 2026", "50% Discount", "All Services / Products"
    - Correct aspect ratio as specified

    Security Features:
    - API Key Authentication (optional, configured via API_KEY env var)
    - Rate Limiting (10 requests/minute, 100 requests/day per IP)
    - Content Moderation (prevents inappropriate business names)

    Args:
        payload: Image generation request with business details
        http_request: FastAPI request object (for IP tracking)
        api_key: API key from X-API-Key header (optional)

    Returns:
        Response containing the URL of the generated image

    Raises:
        HTTPException: If authentication fails, rate limit exceeded, or generation fails
    """
    # Security Layer 1: API Key Authentication
    # Verify API key if authentication is enabled (set API_KEY in .env)
    verify_api_key(api_key)

    # Security Layer 2: Rate Limiting
    # Prevent spam and control costs (DALL-E charges per image)
    if settings.ENABLE_RATE_LIMITING:
        client_ip = get_client_ip(http_request)
        rate_limiter.check_rate_limit(client_ip)
        logger.info(f"Rate limit check passed for IP: {client_ip}")

    # Security Layer 3: Content Moderation (AI-Powered)
    # Uses OpenAI Moderation API to detect inappropriate content
    # Detects: sexual content, hate speech, violence, self-harm, etc.
    # Fallback to keyword blacklist if API unavailable
    await content_moderator.is_appropriate(payload.business_name)
    logger.info(f"Content moderation passed for: {payload.business_name}")

    logger.info(f"Received image generation request for business: {payload.business_name}")
    logger.info(f"Aspect ratio: {payload.aspect_ratio}")

    try:
        # Initialize image generator service
        image_service = ImageGeneratorService()

        # Generate the promotional image
        final_image_url, background_image_url = await image_service.generate_promo_image(payload)

        logger.info(f"Successfully generated image: {final_image_url}")

        # Return layered URLs or single URL based on request
        if payload.return_layers:
            return GeneratePromoImageResponse(
                image_urls=ImageUrls(
                    background_image_url=background_image_url,
                    final_image_url=final_image_url
                )
            )
        else:
            return GeneratePromoImageResponse(image_url=final_image_url)

    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error generating image: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate promotional image: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
