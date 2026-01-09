"""
Main FastAPI application.
Production-ready with CORS, rate limiting, static files, health check.
"""

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.core.logger import logger
from app.api.v1.endpoints import promo


# Rate limiter
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting AI Image Generation Service")
    logger.info(f"OpenAI Model: {settings.DALLE_MODEL}")
    logger.info(f"Max Retries: {settings.MAX_RETRIES}")

    # Ensure static directory exists
    static_path = Path(settings.STATIC_DIR)
    static_path.mkdir(parents=True, exist_ok=True)
    logger.info(f"Static directory: {static_path.absolute()}")

    yield

    # Shutdown
    logger.info("Shutting down AI Image Generation Service")


# Initialize FastAPI app
app = FastAPI(
    title="AI Image Generation Service",
    description="Production-ready API for generating New Year 2026 promotional images with AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add rate limiter state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Global exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "status": "error"}
    )


# Health check endpoint
@app.get(
    "/health",
    tags=["Health"],
    summary="Health Check",
    description="Check if the service is running"
)
async def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Service health status
    """
    return {
        "status": "healthy",
        "service": "AI Image Generation Service",
        "version": "1.0.0"
    }


# Include API routers
app.include_router(
    promo.router,
    prefix="/api",
    tags=["Promo Image Generation"]
)


# Mount static files
static_path = Path(settings.STATIC_DIR)
if static_path.exists():
    app.mount(
        settings.STATIC_URL_PATH,
        StaticFiles(directory=str(static_path.parent)),
        name="static"
    )
    logger.info(f"Static files mounted at {settings.STATIC_URL_PATH}")


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.

    Returns:
        dict: API information
    """
    return {
        "service": "AI Image Generation Service",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "api_endpoint": "/api/generate-promo-image"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
