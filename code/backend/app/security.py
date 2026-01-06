"""
Security middleware and utilities
Provides authentication, rate limiting, and content moderation
"""

import time
from typing import Dict, Optional
from collections import defaultdict
from fastapi import Request, HTTPException, status
from fastapi.security import APIKeyHeader

from app.config import settings

# API Key authentication scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class RateLimiter:
    """
    Simple in-memory rate limiter

    Tracks requests per IP address with both per-minute and per-day limits.
    In production, use Redis or similar for distributed rate limiting.
    """

    def __init__(self):
        # Store: {ip_address: {minute: count, day: count, last_reset: timestamp}}
        self.requests: Dict[str, Dict] = defaultdict(
            lambda: {"minute": 0, "day": 0, "last_minute_reset": 0, "last_day_reset": 0}
        )

    def check_rate_limit(self, client_ip: str) -> bool:
        """
        Check if client has exceeded rate limits

        Args:
            client_ip: Client IP address

        Returns:
            True if within limits, False if exceeded

        Raises:
            HTTPException: If rate limit exceeded
        """
        current_time = time.time()
        client_data = self.requests[client_ip]

        # Reset per-minute counter (every 60 seconds)
        if current_time - client_data["last_minute_reset"] >= 60:
            client_data["minute"] = 0
            client_data["last_minute_reset"] = current_time

        # Reset per-day counter (every 24 hours)
        if current_time - client_data["last_day_reset"] >= 86400:  # 86400 seconds = 24 hours
            client_data["day"] = 0
            client_data["last_day_reset"] = current_time

        # Check limits
        if client_data["minute"] >= settings.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: Maximum {settings.RATE_LIMIT_PER_MINUTE} requests per minute"
            )

        if client_data["day"] >= settings.RATE_LIMIT_PER_DAY:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Daily rate limit exceeded: Maximum {settings.RATE_LIMIT_PER_DAY} requests per day"
            )

        # Increment counters
        client_data["minute"] += 1
        client_data["day"] += 1

        return True


# Global rate limiter instance
rate_limiter = RateLimiter()


def verify_api_key(api_key: Optional[str] = None) -> bool:
    """
    Verify API key if authentication is enabled

    Args:
        api_key: API key from request header

    Returns:
        True if valid or authentication disabled

    Raises:
        HTTPException: If API key is invalid or missing
    """
    # If API_KEY is not configured, authentication is disabled
    if not settings.API_KEY:
        return True

    # If API_KEY is configured, require it in requests
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is required. Provide X-API-Key header."
        )

    if api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key"
        )

    return True


def get_client_ip(request: Request) -> str:
    """
    Extract client IP address from request

    Handles X-Forwarded-For header for proxied requests.

    Args:
        request: FastAPI request object

    Returns:
        Client IP address
    """
    # Check for X-Forwarded-For header (for reverse proxy/load balancer)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take first IP in the chain
        return forwarded_for.split(",")[0].strip()

    # Fallback to direct client IP
    return request.client.host if request.client else "unknown"


class ContentModerator:
    """
    Content moderation to prevent inappropriate image generation

    Uses two-layer approach:
    1. OpenAI Moderation API (primary) - AI-powered, context-aware
    2. Keyword blacklist (fallback) - Simple keyword matching

    The OpenAI Moderation API detects:
    - Sexual content
    - Hate speech
    - Violence
    - Self-harm
    - And more categories with high accuracy
    """

    # Blacklist of inappropriate terms (fallback/backup layer)
    # Used if OpenAI Moderation API fails or as additional check
    INAPPROPRIATE_TERMS = [
        "porn", "sex", "nude", "naked", "nsfw",
        "violence", "gore", "drug", "weapon",
        "hate", "racist", "offensive"
    ]

    @staticmethod
    async def is_appropriate(business_name: str) -> bool:
        """
        Check if business name is appropriate using AI moderation

        Two-layer approach:
        1. OpenAI Moderation API (primary) - Detects context, synonyms, slang
        2. Keyword blacklist (fallback) - Simple keyword matching

        Args:
            business_name: Business name to check

        Returns:
            True if appropriate

        Raises:
            HTTPException: If content is inappropriate
        """
        # Layer 1: OpenAI Moderation API (Primary)
        # More powerful - detects context, synonyms, variations
        try:
            from openai import AsyncOpenAI
            from app.config import settings

            client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

            # Call OpenAI Moderation API
            response = await client.moderations.create(input=business_name)
            result = response.results[0]

            # Check if content is flagged
            if result.flagged:
                # Get categories that were flagged
                flagged_categories = [
                    category for category, flagged in result.categories.model_dump().items()
                    if flagged
                ]

                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Inappropriate content detected by AI moderation. "
                           f"Flagged categories: {', '.join(flagged_categories)}"
                )

            # Content passed AI moderation
            return True

        except HTTPException:
            # Re-raise HTTPException (content was flagged)
            raise
        except Exception as e:
            # If OpenAI Moderation API fails, fall back to keyword check
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"OpenAI Moderation API error, using fallback: {e}")

            # Layer 2: Keyword Blacklist (Fallback)
            # Simple keyword matching if AI moderation unavailable
            return ContentModerator._check_blacklist(business_name)

    @staticmethod
    def _check_blacklist(business_name: str) -> bool:
        """
        Fallback method: Check against keyword blacklist

        Used when OpenAI Moderation API is unavailable.
        Less sophisticated than AI moderation.

        Args:
            business_name: Business name to check

        Returns:
            True if appropriate

        Raises:
            HTTPException: If inappropriate keyword detected
        """
        business_name_lower = business_name.lower()

        # Check against blacklist
        for term in ContentModerator.INAPPROPRIATE_TERMS:
            if term in business_name_lower:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Inappropriate content detected (keyword match). "
                           f"Business name cannot contain inappropriate terms."
                )

        return True


# Global content moderator instance
content_moderator = ContentModerator()
