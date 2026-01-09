"""
Tests for validation utilities.
"""

import pytest
from app.utils.validators import (
    calculate_aspect_dimensions,
    _check_new_year_text,
    _check_discount_text,
    _check_services_text
)


class TestAspectRatioDimensions:
    """Tests for aspect ratio dimension calculation."""

    def test_square_aspect_ratio(self):
        """Test 1:1 aspect ratio returns square dimensions."""
        width, height = calculate_aspect_dimensions("1:1")
        assert width == 1024
        assert height == 1024

    def test_portrait_aspect_ratio(self):
        """Test portrait aspect ratios return portrait dimensions."""
        width, height = calculate_aspect_dimensions("9:16")
        assert width == 1024
        assert height == 1792

        width, height = calculate_aspect_dimensions("3:4")
        assert width == 1024
        assert height == 1792

    def test_landscape_aspect_ratio(self):
        """Test landscape aspect ratios return landscape dimensions."""
        width, height = calculate_aspect_dimensions("16:9")
        assert width == 1792
        assert height == 1024

        width, height = calculate_aspect_dimensions("4:3")
        assert width == 1792
        assert height == 1024

    def test_invalid_aspect_ratio(self):
        """Test invalid aspect ratio falls back to square."""
        width, height = calculate_aspect_dimensions("invalid")
        assert width == 1024
        assert height == 1024


class TestTextValidation:
    """Tests for text validation functions."""

    def test_check_new_year_text_positive(self):
        """Test detection of New Year text."""
        assert _check_new_year_text("happy new year 2026") is True
        assert _check_new_year_text("Happy New Year 2026!") is True
        assert _check_new_year_text("HAPPY NEW YEAR 2026") is True

    def test_check_new_year_text_negative(self):
        """Test rejection of incorrect New Year text."""
        assert _check_new_year_text("happy new year 2025") is False
        assert _check_new_year_text("happy new") is False

    def test_check_discount_text_positive(self):
        """Test detection of discount text."""
        assert _check_discount_text("50% discount") is True
        assert _check_discount_text("50 % discount") is True
        assert _check_discount_text("50 percent discount") is True

    def test_check_discount_text_negative(self):
        """Test rejection of incorrect discount text."""
        assert _check_discount_text("30% discount") is False
        assert _check_discount_text("discount") is False

    def test_check_services_text_positive(self):
        """Test detection of services text."""
        assert _check_services_text("all services") is True
        assert _check_services_text("all products") is True
        assert _check_services_text("all services and products") is True

    def test_check_services_text_negative(self):
        """Test rejection of incorrect services text."""
        assert _check_services_text("some services") is False
        assert _check_services_text("products") is False
