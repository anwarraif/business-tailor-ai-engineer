"""
Pydantic models for OCR validation.
"""

from typing import Optional
from pydantic import BaseModel, Field


class OCRResult(BaseModel):
    """
    OCR validation result.

    Attributes:
        is_valid: Whether the image passes validation
        extracted_text: Text extracted from the image
        has_new_year_text: Whether "Happy New Year 2026" is present
        has_discount_text: Whether "50% Discount" is present
        has_all_services_text: Whether "All Services" or "All Products" is present
        layout_correct: Whether layout is correct (logo top-right, product center)
        error_message: Error message if validation fails
    """

    is_valid: bool = Field(..., description="Validation passed")
    extracted_text: str = Field(default="", description="Extracted text from image")
    has_new_year_text: bool = Field(default=False, description="Contains 'Happy New Year 2026'")
    has_discount_text: bool = Field(default=False, description="Contains '50% Discount'")
    has_all_services_text: bool = Field(default=False, description="Contains 'All Services/Products'")
    layout_correct: bool = Field(default=False, description="Layout is correct")
    error_message: Optional[str] = Field(default=None, description="Error message if invalid")

    def __str__(self) -> str:
        """String representation of validation result."""
        if self.is_valid:
            return "OCR Validation PASSED"
        return f"OCR Validation FAILED: {self.error_message}"
