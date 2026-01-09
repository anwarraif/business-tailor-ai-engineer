"""
Custom exceptions for the application.
"""


class ImageGenerationError(Exception):
    """Raised when image generation fails."""
    pass


class ValidationError(Exception):
    """Raised when OCR validation fails after max retries."""
    pass


class DownloadError(Exception):
    """Raised when image download fails."""
    pass


class StorageError(Exception):
    """Raised when image storage fails."""
    pass
