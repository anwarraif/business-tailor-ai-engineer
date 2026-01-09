"""
Dependency injection module for FastAPI.
Provides singleton instances for services.
"""

from functools import lru_cache
from openai import AsyncOpenAI
from app.core.config import settings


@lru_cache()
def get_openai_client() -> AsyncOpenAI:
    """
    Get singleton OpenAI async client.

    Returns:
        AsyncOpenAI: Configured OpenAI client
    """
    return AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
