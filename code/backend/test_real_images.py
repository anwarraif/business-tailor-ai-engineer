"""
Test script with real-world image URLs (Pexels + Canva)
Demonstrates both single URL and layered URLs responses
"""

import requests
import json

API_URL = "http://localhost:8080/api/generate-promo-image"

# Real-world image URLs
PRODUCT_IMAGE = "https://images.pexels.com/photos/312418/pexels-photo-312418.jpeg"
LOGO_IMAGE = "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg"

def test_single_url_response():
    """Test with single URL response (return_layers=False)"""
    print("=" * 80)
    print("TEST 1: Single URL Response")
    print("=" * 80)

    payload = {
        "business_name": "Coffee House",
        "logo_url": LOGO_IMAGE,
        "product_image_url": PRODUCT_IMAGE,
        "aspect_ratio": "9:16",
        "return_layers": False  # Single URL only
    }

    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))

    print("\nSending request...")
    response = requests.post(API_URL, json=payload, timeout=120)

    print(f"\nStatus Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("\nResponse (Single URL):")
        print(json.dumps(result, indent=2))
        print(f"\n Generated Image URL: {result['image_url']}")
        print(f"   Open in browser: {result['image_url']}")
    else:
        print(f"\nError: {response.text}")

    return response


def test_layered_urls_response():
    """Test with layered URLs response (return_layers=True)"""
    print("\n\n")
    print("=" * 80)
    print("TEST 2: Layered URLs Response (Multiple URLs)")
    print("=" * 80)

    payload = {
        "business_name": "Coffee House",
        "logo_url": LOGO_IMAGE,
        "product_image_url": PRODUCT_IMAGE,
        "aspect_ratio": "9:16",
        "return_layers": True  # Get both background and final URLs
    }

    print("\nRequest Payload:")
    print(json.dumps(payload, indent=2))

    print("\nSending request...")
    response = requests.post(API_URL, json=payload, timeout=120)

    print(f"\nStatus Code: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("\nResponse (Layered URLs):")
        print(json.dumps(result, indent=2))

        if 'image_urls' in result:
            print(f"\nBackground Image URL: {result['image_urls']['background_image_url']}")
            print(f"   Open in browser: {result['image_urls']['background_image_url']}")
            print(f"\nFinal Composed Image URL: {result['image_urls']['final_image_url']}")
            print(f"   Open in browser: {result['image_urls']['final_image_url']}")
    else:
        print(f"\nError: {response.text}")

    return response


def main():
    """Run both tests"""
    print("\n" + "=" * 80)
    print("Real-World Image URL Testing")
    print("=" * 80)
    print(f"\nProduct Image: {PRODUCT_IMAGE}")
    print(f"Logo Image: {LOGO_IMAGE}")
    print("\nNote: Each test takes 20-40 seconds due to DALL-E generation time")
    print("=" * 80)

    try:
        # Test 1: Single URL
        response1 = test_single_url_response()

        # Test 2: Layered URLs
        response2 = test_layered_urls_response()

        # Summary
        print("\n\n")
        print("=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"Test 1 (Single URL): {' PASSED' if response1.status_code == 200 else '❌ FAILED'}")
        print(f"Test 2 (Layered URLs): {' PASSED' if response2.status_code == 200 else '❌ FAILED'}")
        print("=" * 80)

    except requests.exceptions.ConnectionError:
        print("\nError: Cannot connect to API")
        print("   Make sure the server is running on http://localhost:8080")
    except requests.exceptions.Timeout:
        print("\n Error: Request timeout (>120s)")
        print("   DALL-E generation is taking too long")
    except Exception as e:
        print(f"\n Error: {str(e)}")


if __name__ == "__main__":
    main()
