# Quick Start Guide

Get up and running with the New Year 2026 Promo Image Generator in 5 minutes!

## Prerequisites

- Python 3.11+ OR Docker
- OpenAI API key with DALL-E 3 access

## Option 1: Run with Python (Local Development)

### Step 1: Install Dependencies

```bash
# Navigate to backend directory
cd code/backend

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

### Step 3: Run the API

```bash
# Start the server
python main.py

# Or with uvicorn directly:
uvicorn main:app --reload
```

The API will be available at:
- **API**: http://localhost:8080
- **Docs**: http://localhost:8080/docs
- **Health**: http://localhost:8080/health

### Step 4: Test the API

```bash
# In a new terminal, run the test script
python test_api.py
```

## Option 2: Run with Docker (Production-like)

### Step 1: Build and Run

```bash
# Navigate to backend directory
cd code/backend

# Set your OpenAI API key
export OPENAI_API_KEY=sk-your-key-here

# Build and run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f
```

### Step 2: Test

```bash
# Test the API
curl http://localhost:8080/health
```

## Make Your First Request

### Example 1: Single URL Response (Quick Test)

**Using cURL:**
```bash
curl -X POST "http://localhost:8080/api/generate-promo-image" \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Coffee House",
    "logo_url": "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg",
    "product_image_url": "https://images.pexels.com/photos/312418/pexels-photo-312418.jpeg",
    "aspect_ratio": "9:16"
  }'
```

**Using Python:**
```python
import requests

response = requests.post(
    "http://localhost:8080/api/generate-promo-image",
    json={
        "business_name": "Coffee House",
        "logo_url": "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg",
        "product_image_url": "https://images.pexels.com/photos/312418/pexels-photo-312418.jpeg",
        "aspect_ratio": "9:16"
    }
)

print(response.json())
# Output: {"image_url": "http://localhost:8080/generated_images/final/promo-2026-xxx.png"}
```

### Example 2: Multiple URLs (Background + Final)

```python
import requests

response = requests.post(
    "http://localhost:8080/api/generate-promo-image",
    json={
        "business_name": "Coffee House",
        "logo_url": "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg",
        "product_image_url": "https://images.pexels.com/photos/312418/pexels-photo-312418.jpeg",
        "aspect_ratio": "9:16",
        "return_layers": True  # Get both background and final
    }
)

result = response.json()
print(f"Background: {result['image_urls']['background_image_url']}")
print(f"Final: {result['image_urls']['final_image_url']}")
```

### Automated Testing Script

Run the comprehensive test script:

```bash
python test_real_images.py
```

This will test both single URL and layered URLs responses with real-world images.

### Using the Interactive Docs

1. Open http://localhost:8080/docs
2. Click on `POST /api/generate-promo-image`
3. Click "Try it out"
4. Fill in the request body with this example:
   ```json
   {
     "business_name": "Tech Solutions Inc",
     "logo_url": "https://picsum.photos/300",
     "product_image_url": "https://picsum.photos/600",
     "aspect_ratio": "9:16"
   }
   ```

   **Alternative image URLs if the above doesn't work:**
   - Logo: `https://dummyimage.com/300x300/0000ff/ffffff&text=LOGO`
   - Product: `https://dummyimage.com/600x600/ff0000/ffffff&text=PRODUCT`

   **Or use any publicly accessible image URLs you have**

5. Click "Execute"
6. Wait 20-40 seconds for the image to be generated
7. The response will contain the image URL that you can open in your browser

## Using Your Own Images

### Option 1: Using Google Images

You **can** use images from Google, but you need to get the **direct image URL**:

1. Search for your image on Google Images
2. Click on the image to open it
3. Click "Visit" to go to the source website
4. Right-click on the image
5. Select **"Copy Image Address"** or **"Copy Image Link"**
6. Use that URL in the API request

**Important:**
- The URL must be a **direct link** to the image file (ending in .jpg, .png, .webp, etc.)
- The URL must be **publicly accessible** (no login required)
- Google's proxy URLs (encrypted-tbn0.gstatic.com) may not work

**Example of correct URL format:**
```
https://example.com/images/logo.png
https://cdn.example.com/products/item123.jpg
```

**Example of incorrect URL format:**
```
https://www.google.com/imgres?imgurl=...
https://encrypted-tbn0.gstatic.com/...
```

### Option 2: Upload to Image Hosting (Recommended)

For more reliable results, upload your images to a free hosting service:

**Free Image Hosting Options:**
- **Imgur**: imgur.com (no registration required)
- **Postimages**: postimages.org
- **ImgBB**: imgbb.com
- **Cloudinary**: cloudinary.com (free tier)

**Steps:**
1. Go to any image hosting site (e.g., imgur.com)
2. Upload your logo and product images
3. Copy the **"Direct Link"** or **"Direct Image URL"**
4. Use that URL in your API request

**Example with Imgur:**
```json
{
  "business_name": "My Store",
  "logo_url": "https://i.imgur.com/abc123.png",
  "product_image_url": "https://i.imgur.com/xyz789.jpg",
  "aspect_ratio": "9:16"
}
```

### Option 3: Use Local URLs (Development Only)

If you're running a local web server, you can serve images from your computer:

```bash
# Serve current directory on port 8000
python -m http.server 8000
```

Then use URLs like:
```
http://localhost:8000/logo.png
http://localhost:8000/product.jpg
```

### Getting Layered Images (Background + Final)

If you want to get both the background image (from DALL-E) and the final composed image, set `return_layers` to `true`:

```json
{
  "business_name": "Tech Solutions Inc",
  "logo_url": "https://picsum.photos/300",
  "product_image_url": "https://picsum.photos/600",
  "aspect_ratio": "9:16",
  "return_layers": true
}
```

**Response format:**
```json
{
  "image_urls": {
    "background_image_url": "http://localhost:8080/generated_images/backgrounds/bg-xxxxx.png",
    "final_image_url": "http://localhost:8080/generated_images/final/promo-2026-xxxxx.png"
  }
}
```

**Use cases:**
- Get the pure DALL-E background for other projects
- Compare background vs final composition
- Use background in different layouts
- Archive both versions

## Expected Response Time

- **First request**: 20-40 seconds (DALL-E 3 generation + composition)
- **Subsequent requests**: 20-40 seconds (each request generates a new unique image)

## View Generated Images

Generated images are saved to:
```
generated_images/
├── backgrounds/     # AI-generated backgrounds
└── final/          # Final composed images
```

Access via URL: `http://localhost:8080/generated_images/final/promo-2026-xxx.png`

## Troubleshooting

### Error: "OPENAI_API_KEY not configured"

Make sure your `.env` file contains:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### Error: Port 8080 already in use

```bash
# Change port in main.py or use:
uvicorn main:app --port 8001
```

### Docker: Container not starting

```bash
# Check logs
docker-compose logs

# Rebuild container
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Security Features (Optional)

### Enable API Key Authentication

```bash
# In .env file, uncomment and set:
API_KEY=your-secret-key-123

# Then use with requests:
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "X-API-Key: your-secret-key-123" \
  -H "Content-Type: application/json" \
  -d '{"business_name":"Test",...}'
```

### Configure Rate Limiting

```bash
# In .env file (already enabled by default):
ENABLE_RATE_LIMITING=True
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_DAY=100
```

### Test Security Features

```bash
# Test content moderation (should fail with 400)
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Inappropriate porn content",
    "logo_url": "https://via.placeholder.com/300",
    "product_image_url": "https://via.placeholder.com/600",
    "aspect_ratio": "9:16"
  }'

# Test rate limiting (requests 11-15 should return 429)
for i in {1..15}; do
  echo "Request $i"
  python test_api.py
done
```

For complete security documentation, see `../../documents/SECURITY_FEATURES.md`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- See [../../documents/SECURITY_FEATURES.md](../../documents/SECURITY_FEATURES.md) for security setup
- Customize font sizes and colors in [app/config.py](app/config.py)
- Modify the DALL-E prompt in [app/services/dalle_service.py](app/services/dalle_service.py)
- Add your own fonts to improve text rendering

## Support

For issues or questions, check the main README.md or contact support.
