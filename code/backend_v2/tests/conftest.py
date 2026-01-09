"""
Pytest configuration and fixtures.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """
    FastAPI test client fixture.

    Usage:
        def test_endpoint(client):
            response = client.get("/health")
            assert response.status_code == 200
    """
    return TestClient(app)


@pytest.fixture
def sample_promo_request():
    """
    Sample promo request data for testing.
    """
    return {
        "business_name": "Test Studio",
        "logo_url": "https://via.placeholder.com/200",
        "product_image_url": "https://via.placeholder.com/400",
        "aspect_ratio": "1:1"
    }
