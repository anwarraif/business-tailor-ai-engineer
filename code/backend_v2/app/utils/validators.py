"""
Validation utilities for OCR and text accuracy.
"""

import re
from typing import Tuple
from app.models.ocr import OCRResult
from app.core.logger import logger


def parse_ocr_response(response_text: str) -> OCRResult:
    """
    Parse GPT-4o-mini Vision response for OCR validation.

    Args:
        response_text: Raw response from Vision API

    Returns:
        OCRResult: Parsed validation result
    """
    text_lower = response_text.lower()

    # Check for required texts (case-insensitive, flexible matching)
    has_new_year = _check_new_year_text(text_lower)
    has_discount = _check_discount_text(text_lower)
    has_services = _check_services_text(text_lower)

    # Check layout mentions
    layout_correct = _check_layout(text_lower)

    # Overall validation
    is_valid = has_new_year and has_discount and has_services and layout_correct

    error_messages = []
    if not has_new_year:
        error_messages.append("Missing or incorrect 'Happy New Year 2026'")
    if not has_discount:
        error_messages.append("Missing or incorrect '50% Discount'")
    if not has_services:
        error_messages.append("Missing 'All Services' or 'All Products'")
    if not layout_correct:
        error_messages.append("Layout positioning incorrect")

    error_message = "; ".join(error_messages) if error_messages else None

    result = OCRResult(
        is_valid=is_valid,
        extracted_text=response_text,
        has_new_year_text=has_new_year,
        has_discount_text=has_discount,
        has_all_services_text=has_services,
        layout_correct=layout_correct,
        error_message=error_message
    )

    logger.info(f"OCR Validation Result: {result}")
    return result


def _check_new_year_text(text: str) -> bool:
    """Check if 'Happy New Year 2026' is present."""
    patterns = [
        r"happy\s+new\s+year\s+2026",
        r"happy\s+newyear\s+2026",
        r"happynewyear\s+2026"
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False


def _check_discount_text(text: str) -> bool:
    """Check if '50% Discount' is present."""
    patterns = [
        r"50%\s+discount",
        r"50\s*%\s*discount",
        r"50\s+percent\s+discount"
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False


def _check_services_text(text: str) -> bool:
    """Check if 'All Services' or 'All Products' is present."""
    patterns = [
        r"all\s+services",
        r"all\s+products",
        r"all\s+services\s+and\s+products",
        r"all\s+services\s*/\s*products"
    ]
    for pattern in patterns:
        if re.search(pattern, text):
            return True
    return False


def _check_layout(text: str) -> bool:
    """
    Check if layout description mentions correct positioning.

    Returns True if text mentions:
    - Logo in top-right or right side
    - Product in center or middle
    """
    # Check for logo position
    logo_ok = any([
        "logo" in text and "top" in text and "right" in text,
        "logo" in text and "right" in text and "corner" in text,
        "top-right" in text and ("logo" in text or "brand" in text)
    ])

    # Check for product position
    product_ok = any([
        "product" in text and "center" in text,
        "product" in text and "middle" in text,
        "center" in text and "image" in text,
        "centered" in text
    ])

    return logo_ok and product_ok


def calculate_aspect_dimensions(aspect_ratio: str) -> Tuple[int, int]:
    """
    Calculate pixel dimensions based on aspect ratio for DALL-E 3.

    DALL-E 3 supports: 1024x1024, 1024x1792, 1792x1024

    Args:
        aspect_ratio: Aspect ratio string (e.g., "9:16", "16:9", "1:1")

    Returns:
        Tuple[int, int]: (width, height) in pixels
    """
    try:
        width_ratio, height_ratio = map(int, aspect_ratio.split(":"))

        # Calculate which DALL-E size to use
        if width_ratio == height_ratio:
            # Square: 1024x1024
            return (1024, 1024)
        elif width_ratio > height_ratio:
            # Landscape: 1792x1024
            return (1792, 1024)
        else:
            # Portrait: 1024x1792
            return (1024, 1792)

    except Exception as e:
        logger.warning(f"Invalid aspect ratio '{aspect_ratio}', defaulting to 1:1. Error: {e}")
        return (1024, 1024)
