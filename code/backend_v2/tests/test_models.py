"""
Tests for Pydantic models.
"""

import pytest
from pydantic import ValidationError
from app.models.api import PromoRequest, PromoResponse
from app.models.ocr import OCRResult


class TestPromoRequest:
    """Tests for PromoRequest model."""

    def test_valid_promo_request(self):
        """Test valid promo request passes validation."""
        data = {
            "business_name": "Test Studio",
            "logo_url": "https://example.com/logo.png",
            "product_image_url": "https://example.com/product.png",
            "aspect_ratio": "9:16"
        }
        request = PromoRequest(**data)
        assert request.business_name == "Test Studio"
        assert request.aspect_ratio == "9:16"

    def test_invalid_logo_url(self):
        """Test invalid logo URL raises validation error."""
        data = {
            "business_name": "Test Studio",
            "logo_url": "not-a-url",
            "product_image_url": "https://example.com/product.png",
            "aspect_ratio": "9:16"
        }
        with pytest.raises(ValidationError):
            PromoRequest(**data)

    def test_invalid_aspect_ratio_format(self):
        """Test invalid aspect ratio format raises validation error."""
        data = {
            "business_name": "Test Studio",
            "logo_url": "https://example.com/logo.png",
            "product_image_url": "https://example.com/product.png",
            "aspect_ratio": "invalid"
        }
        with pytest.raises(ValidationError):
            PromoRequest(**data)

    def test_empty_business_name(self):
        """Test empty business name raises validation error."""
        data = {
            "business_name": "",
            "logo_url": "https://example.com/logo.png",
            "product_image_url": "https://example.com/product.png",
            "aspect_ratio": "1:1"
        }
        with pytest.raises(ValidationError):
            PromoRequest(**data)


class TestPromoResponse:
    """Tests for PromoResponse model."""

    def test_valid_promo_response(self):
        """Test valid promo response."""
        response = PromoResponse(
            image_url="http://localhost:8000/static/generated/test.png",
            status="success"
        )
        assert response.status == "success"
        assert "test.png" in response.image_url


class TestOCRResult:
    """Tests for OCRResult model."""

    def test_valid_ocr_result(self):
        """Test valid OCR result creation."""
        result = OCRResult(
            is_valid=True,
            extracted_text="Happy New Year 2026 50% Discount",
            has_new_year_text=True,
            has_discount_text=True,
            has_all_services_text=True,
            layout_correct=True
        )
        assert result.is_valid is True
        assert result.error_message is None

    def test_invalid_ocr_result(self):
        """Test invalid OCR result with error message."""
        result = OCRResult(
            is_valid=False,
            extracted_text="Some text",
            has_new_year_text=False,
            has_discount_text=False,
            has_all_services_text=False,
            layout_correct=False,
            error_message="Missing required text"
        )
        assert result.is_valid is False
        assert result.error_message == "Missing required text"
