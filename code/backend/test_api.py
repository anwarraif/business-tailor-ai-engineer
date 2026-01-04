"""
Test script for New Year 2026 Promo Image Generator API
"""

import requests
import json
import time


def test_health_check():
    """Test the health check endpoint"""
    print("\n" + "="*60)
    print("Testing Health Check Endpoint")
    print("="*60)

    url = "http://localhost:8000/health"

    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        return False


def test_generate_promo_image():
    """Test the promotional image generation endpoint"""
    print("\n" + "="*60)
    print("Testing Promo Image Generation")
    print("="*60)

    url = "http://localhost:8000/api/generate-promo-image"

    # Test payload with placeholder images
    payload = {
        "business_name": "Tech Solutions Inc",
        "logo_url": "https://via.placeholder.com/300x300/0000FF/FFFFFF?text=LOGO",
        "product_image_url": "https://via.placeholder.com/600x600/FF0000/FFFFFF?text=PRODUCT",
        "aspect_ratio": "9:16"
    }

    print(f"\nRequest Payload:")
    print(json.dumps(payload, indent=2))

    try:
        print("\nSending request... (this may take 20-40 seconds)")
        start_time = time.time()

        response = requests.post(url, json=payload, timeout=120)

        elapsed_time = time.time() - start_time

        print(f"\nStatus Code: {response.status_code}")
        print(f"Response Time: {elapsed_time:.2f} seconds")

        if response.status_code == 200:
            result = response.json()
            print(f"\nSuccess! Generated Image URL:")
            print(result['image_url'])
            return True
        else:
            print(f"\nError Response:")
            print(json.dumps(response.json(), indent=2))
            return False

    except requests.exceptions.Timeout:
        print("\nError: Request timed out after 120 seconds")
        return False
    except Exception as e:
        print(f"\nError: {str(e)}")
        return False


def test_different_aspect_ratios():
    """Test different aspect ratios"""
    print("\n" + "="*60)
    print("Testing Different Aspect Ratios")
    print("="*60)

    url = "http://localhost:8000/api/generate-promo-image"

    aspect_ratios = ["9:16", "16:9", "1:1", "4:3"]

    for ratio in aspect_ratios:
        print(f"\n--- Testing aspect ratio: {ratio} ---")

        payload = {
            "business_name": f"Test Business ({ratio})",
            "logo_url": "https://via.placeholder.com/300x300/00FF00/000000?text=LOGO",
            "product_image_url": "https://via.placeholder.com/600x600/FFFF00/000000?text=PRODUCT",
            "aspect_ratio": ratio
        }

        try:
            print(f"Sending request for {ratio}...")
            start_time = time.time()

            response = requests.post(url, json=payload, timeout=120)
            elapsed_time = time.time() - start_time

            if response.status_code == 200:
                result = response.json()
                print(f"✓ Success ({elapsed_time:.2f}s): {result['image_url']}")
            else:
                print(f"✗ Failed: {response.json()}")

        except Exception as e:
            print(f"✗ Error: {str(e)}")


def test_invalid_inputs():
    """Test API validation with invalid inputs"""
    print("\n" + "="*60)
    print("Testing Input Validation")
    print("="*60)

    url = "http://localhost:8000/api/generate-promo-image"

    # Test cases with invalid inputs
    test_cases = [
        {
            "name": "Invalid aspect ratio format",
            "payload": {
                "business_name": "Test",
                "logo_url": "https://example.com/logo.png",
                "product_image_url": "https://example.com/product.png",
                "aspect_ratio": "invalid"
            }
        },
        {
            "name": "Empty business name",
            "payload": {
                "business_name": "",
                "logo_url": "https://example.com/logo.png",
                "product_image_url": "https://example.com/product.png",
                "aspect_ratio": "9:16"
            }
        },
        {
            "name": "Invalid URL",
            "payload": {
                "business_name": "Test",
                "logo_url": "not-a-valid-url",
                "product_image_url": "https://example.com/product.png",
                "aspect_ratio": "9:16"
            }
        }
    ]

    for test_case in test_cases:
        print(f"\n--- {test_case['name']} ---")

        try:
            response = requests.post(url, json=test_case['payload'])

            if response.status_code == 400 or response.status_code == 422:
                print(f"✓ Correctly rejected with status {response.status_code}")
                print(f"  Error: {response.json().get('detail', 'No detail')}")
            else:
                print(f"✗ Unexpected status code: {response.status_code}")

        except Exception as e:
            print(f"✗ Error: {str(e)}")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("New Year 2026 Promo Image Generator - API Test Suite")
    print("="*60)

    # Test 1: Health check
    health_ok = test_health_check()

    if not health_ok:
        print("\n⚠ Health check failed. Make sure the API is running!")
        print("Run: python main.py")
        return

    # Test 2: Basic image generation
    print("\n\nTest 1: Basic Image Generation")
    test_generate_promo_image()

    # Test 3: Different aspect ratios (optional - takes longer)
    response = input("\n\nRun aspect ratio tests? (y/n): ").strip().lower()
    if response == 'y':
        test_different_aspect_ratios()

    # Test 4: Input validation
    print("\n\nTest 2: Input Validation")
    test_invalid_inputs()

    print("\n" + "="*60)
    print("Test Suite Completed")
    print("="*60)


if __name__ == "__main__":
    main()
