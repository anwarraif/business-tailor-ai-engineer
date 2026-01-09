# AI Image Generation Service - New Year 2026 Promotional Images

Production-ready FastAPI service for generating New Year 2026 promotional images using hybrid AI approach (DALL-E 3 for backgrounds + Pillow for precise text/image overlay).

## Table of Contents

- [Overview](#overview)
- [How to Run the Project](#how-to-run-the-project)
- [API Usage](#api-usage)
- [Prompt & Image Generation Strategy](#prompt--image-generation-strategy)
- [Design Decisions and Trade-offs](#design-decisions-and-trade-offs)
- [Text Accuracy Guarantee](#text-accuracy-guarantee)
- [Layout Consistency](#layout-consistency)
- [Limitations](#limitations)
- [Project Structure](#project-structure)

---

## Overview

This service implements a **hybrid approach** for promotional image generation:

1. **DALL-E 3** generates festive New Year 2026 backgrounds (pure decoration, NO text)
2. **Background Cleaning** detects and removes unwanted AI-generated text using GPT-4o-mini Vision
3. **rembg** removes backgrounds from logo and product images for clean object extraction
4. **Pillow** overlays text and images with pixel-perfect positioning

### Tech Stack

- **Language**: Python 3.12
- **Framework**: FastAPI (async/await)
- **AI Models**:
  - DALL-E 3 (background generation)
  - GPT-4o-mini Vision (text detection & OCR validation)
  - rembg (background removal)
- **Image Processing**: Pillow (PIL)
- **Storage**: Local filesystem (configurable for cloud)
- **Deployment**: Docker + Docker Compose

### Key Features

- POST /api/generate-promo-image endpoint
- Multiple aspect ratios: 9:16, 1:1, 16:9, 4:3
- Automatic background removal for logo and product
- 100% text accuracy (no typos, no AI hallucination)
- Consistent layout across all aspect ratios
- Layered output support (background, product overlay, text overlay, final)
- Production features: CORS, rate limiting, health checks, structured logging

---

## How to Run the Project

### Prerequisites

- Docker and Docker Compose installed
- OpenAI API key (for DALL-E 3 and GPT-4o-mini)

### Environment Setup

1. Clone the repository:
```bash
cd code/backend_v2
```

2. Create `.env` file:
```bash
cp .env.example .env
```

3. Edit `.env` and add your OpenAI API key:
```env
OPENAI_API_KEY=sk-your-api-key-here
PORT=8001
```

### Running with Docker (Recommended)

```bash
# Build and start the service
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

The service will be available at:
- API: http://localhost:8001
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc
- Health Check: http://localhost:8001/health

### Running Locally (Without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the service
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

---

## API Usage

### Endpoint

```
POST /api/generate-promo-image
```

### Request Body

```json
{
  "business_name": "Coffee House",
  "logo_url": "https://example.com/logo.png",
  "product_image_url": "https://example.com/product.png",
  "aspect_ratio": "9:16",
  "return_layers": false
}
```

**Parameters:**
- `business_name` (string, required): Business name displayed in top-left corner
- `logo_url` (string, required): URL to business logo image
- `product_image_url` (string, required): URL to product image
- `aspect_ratio` (string, required): Image aspect ratio - "9:16", "1:1", "16:9", "4:3"
- `return_layers` (boolean, optional): If true, returns all image layers separately (default: false)

### Response (Single Image)

```json
{
  "image_url": "http://localhost:8001/static/generated/abc123.png",
  "status": "success"
}
```

### Response (Layered Images)

When `return_layers: true`:

```json
{
  "image_urls": {
    "background_image_url": "http://localhost:8001/static/generated/background-abc123.png",
    "product_overlay_url": "http://localhost:8001/static/generated/product-abc123.png",
    "text_overlay_url": "http://localhost:8001/static/generated/text-abc123.png",
    "final_image_url": "http://localhost:8001/static/generated/final-abc123.png"
  },
  "status": "success"
}
```

### Testing via Swagger UI

1. Open http://localhost:8001/docs
2. Click on POST /api/generate-promo-image
3. Click "Try it out"
4. Enter the request body JSON
5. Click "Execute"
6. View the generated image URL in the response

### Example cURL Request

```bash
curl -X POST "http://localhost:8001/api/generate-promo-image" \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Coffee House",
    "logo_url": "https://marketplace.canva.com/EAGsF1voXMQ/1/0/1600w/canva-cokelat-hitam-minimalis-logo-kopi-qPWUcYN81C0.jpg",
    "product_image_url": "https://insanelygoodrecipes.com/wp-content/uploads/2020/07/Cup-Of-Creamy-Coffee.png",
    "aspect_ratio": "9:16",
    "return_layers": false
  }'
```

---

## Prompt & Image Generation Strategy

### Overall Strategy: Hybrid Approach

This service uses a **3-step hybrid approach** to ensure perfect text accuracy and clean layout:

#### Step 1: Pure Background Generation (DALL-E 3)

DALL-E 3 generates ONLY the background with strict "NO TEXT" constraints:

```python
DALLE_BACKGROUND_PROMPT = """Generate a New Year 2026 themed background image.

CRITICAL REQUIREMENTS:
ABSOLUTELY NO TEXT, NO NUMBERS, NO LETTERS, NO TYPOGRAPHY
ABSOLUTELY NO LOGOS, NO PRODUCT IMAGES

This is BACKGROUND ONLY - a blank canvas for overlays.

LAYOUT ZONES (leave empty for overlays):
- TOP ZONE (0-15% height): Dark gradient, clean area
- CENTER ZONE (30-50% height): COMPLETELY CLEAR for product
- BOTTOM ZONE (60-100% height): Dark gradient for text overlay

VISUAL STYLE:
- Dark color palette (navy blue, charcoal)
- Abstract festive elements ONLY at far edges/corners
- Extremely soft, out-of-focus bokeh lights
- Low saturation, minimal visual noise
- Professional photo backdrop style
"""
```

**Why this works:**
- Separates background decoration from content
- No risk of AI-generated typos in text
- Clean zones for precise overlay work

#### Step 2: Background Text Detection & Cleaning

Even with strict prompts, DALL-E sometimes generates unwanted text. We handle this automatically:

1. **GPT-4o-mini Vision** scans the generated background for any text/numbers
2. If text is detected, apply **automatic cleaning**:
   - Gaussian blur (radius=5) to soften text
   - Brightness reduction to 70%
   - Dark gradient overlay on bottom zone (60-100%)

```python
# Detect unwanted text
has_text, analysis = await detect_unwanted_text_in_background(background)

# Clean if needed
if has_text:
    background = await clean_background_with_darkening(background)
```

**Benefits:**
- No regeneration needed (cleaning takes < 1 second)
- Preserves festive theme
- Dark gradient actually improves text overlay contrast

#### Step 3: Object Extraction (Background Removal)

Before composition, we extract clean objects using **rembg**:

1. **Logo extraction**: Remove background, trim transparent edges, add 5px padding
2. **Product extraction**: Remove background, trim transparent edges, add 10px padding

```python
# Remove backgrounds for clean composition
logo_clean = bg_remover.remove_background(logo_image, alpha_matting=True)
logo_clean = bg_remover.trim_transparent_edges(logo_clean, padding=5)

product_clean = bg_remover.remove_background(product_image, alpha_matting=True)
product_clean = bg_remover.trim_transparent_edges(product_clean, padding=10)
```

**Benefits:**
- No messy white/colored backgrounds from original images
- Clean transparent PNG objects
- Professional appearance on any background

#### Step 4: Precise Text & Image Overlay (Pillow)

Using Pillow, we overlay text and images with exact positioning:

**Layout Structure:**
```
TOP ZONE (10-15%):
  - Business name: top-left at 10% from top
  - Logo: top-right at 10% from top, max 8% of image width

CENTER ZONE (35-40%):
  - Product: EXACTLY centered at 37.5% from top
  - Subtle shadow for depth separation
  - 35% of canvas size

BOTTOM ZONE (70-95%):
  - Dark semi-transparent box (78% opacity)
  - "Happy New Year 2026" (gold, 9% font size)
  - "50% DISCOUNT" (yellow, 12% font size - DOMINANT)
  - "All Services & Products" (white, 6% font size)
  - All text grouped tightly with 8.5% line spacing
```

**Text Rendering:**
```python
# Load fonts based on image height
font_discount = ImageFont.truetype("arial.ttf", size=int(height * 0.12))  # 12% - HUGE
font_large = ImageFont.truetype("arial.ttf", size=int(height * 0.09))     # 9%
font_medium = ImageFont.truetype("arial.ttf", size=int(height * 0.06))    # 6%
font_business = ImageFont.truetype("arial.ttf", size=int(height * 0.04))  # 4%

# Draw text with thick outline for maximum visibility
draw_centered_text_with_outline(
    draw, position, "50% DISCOUNT",
    font_discount, fill_color="yellow", outline_color="black", outline_width=7
)
```

**Why Pillow for text:**
- 100% deterministic (no AI randomness)
- Exact string rendering (no typos possible)
- Pixel-perfect positioning
- Full control over font size, color, outline

---

## Design Decisions and Trade-offs

### 1. Hybrid Approach (DALL-E 3 + Pillow)

**Decision:** Use DALL-E 3 only for backgrounds, Pillow for text/image overlay

**Rationale:**
- DALL-E 3 excels at artistic backgrounds but unreliable for text
- Pillow guarantees exact text with no typos
- Separating concerns provides best of both worlds

**Trade-off:**
- More complex pipeline vs pure DALL-E
- Requires careful prompt engineering
- Worth it for 100% text accuracy

### 2. Background Text Detection & Cleaning

**Decision:** Automatically detect and clean unwanted AI-generated text

**Rationale:**
- Even strict prompts sometimes fail
- Automatic cleaning prevents manual intervention
- Fast (< 1 second) vs regeneration (10-30 seconds)

**Trade-off:**
- Additional GPT-4o-mini Vision API call
- Small cost increase
- Worth it for reliability

### 3. Object Extraction with rembg

**Decision:** Remove backgrounds from logo and product before composition

**Rationale:**
- Clean transparent objects look professional
- No messy white/colored backgrounds
- Better integration with festive background

**Trade-off:**
- Slower processing (rembg model download ~100MB)
- Higher memory usage
- Worth it for professional appearance

### 4. Percentage-Based Positioning

**Decision:** Use percentage-based positioning (10%, 37.5%, 70%) instead of fixed pixels

**Rationale:**
- Works across all aspect ratios (9:16, 1:1, 16:9, 4:3)
- Scales proportionally
- Consistent visual hierarchy

**Trade-off:**
- Slightly more complex calculations
- Worth it for consistency

### 5. Local Storage

**Decision:** Store generated images locally in `/static/generated/`

**Rationale:**
- Simple deployment
- No cloud dependencies
- Easy local development

**Trade-off:**
- Not scalable to multiple servers
- No automatic cleanup
- Migration path to S3/GCS available in code comments

### 6. Hexagonal Architecture

**Decision:** Clean architecture with separated concerns (core, services, api, utils, models)

**Rationale:**
- Testable code
- Easy to swap implementations
- Professional structure

**Trade-off:**
- More files vs monolithic
- Worth it for maintainability

---

## Text Accuracy Guarantee

### How We Ensure 100% Text Accuracy

**Problem:** AI image generation models (DALL-E, Stable Diffusion, etc.) are unreliable for text:
- Typos and spelling errors
- Wrong numbers
- Missing or extra letters
- Unreadable fonts

**Our Solution:** Never let AI generate text. Use Pillow instead.

### Implementation

```python
# Required texts (hardcoded strings - no AI involvement)
text_ny = "Happy New Year 2026"
text_discount = "50% DISCOUNT"
text_services = "All Services & Products"

# Render with Pillow (deterministic, exact)
draw.text(position, text_ny, font=font_large, fill="gold")
```

**Guarantees:**
- Exact string rendering (character-by-character match)
- No typos possible (hardcoded strings)
- No AI hallucination
- Full Unicode support

### Validation (Optional)

We optionally validate with GPT-4o-mini Vision OCR:

```python
# Extract text from final image
ocr_result = await ocr_validator.validate_with_retry(final_image, max_retries=1)

# Check for required texts
assert "Happy New Year 2026" in ocr_result.extracted_texts
assert "50% Discount" in ocr_result.extracted_texts
```

This is for verification only - text is already 100% accurate from Pillow.

---

## Layout Consistency

### How We Achieve Consistent Layout Across All Aspect Ratios

**Challenge:** Different aspect ratios (9:16 portrait, 1:1 square, 16:9 landscape) require different pixel dimensions while maintaining consistent visual layout.

**Solution:** Percentage-based positioning

### Implementation

```python
def compose_promo_image(background, logo, product, business_name):
    width, height = background.size

    # TOP ZONE (10-15%)
    business_pos = (int(width * 0.05), int(height * 0.10))  # 5% from left, 10% from top

    logo_max_size = int(width * 0.08)  # Max 8% of width
    logo_pos = (width - logo_width - int(width * 0.05), int(height * 0.10))

    # CENTER ZONE (35-40%)
    product_center_y = int(height * 0.375)  # 37.5% from top
    product_pos = ((width - product_width) // 2, product_center_y - (product_height // 2))

    # BOTTOM ZONE (70-95%)
    text_block_start = int(height * 0.70)  # 70% from top
    line_spacing = int(height * 0.085)  # 8.5% spacing between lines
```

**Result:**
- Same visual hierarchy across all aspect ratios
- Proportional sizing
- No overlap
- Professional appearance

### Aspect Ratio Mapping

| Aspect Ratio | DALL-E 3 Size | Use Case |
|--------------|---------------|----------|
| 9:16 | 1024x1792 | Instagram Stories, Mobile |
| 1:1 | 1024x1024 | Instagram Feed, Facebook |
| 16:9 | 1792x1024 | YouTube, Web Banners |
| 4:3 | Custom resize | Traditional displays |

---

## Limitations

### Current Limitations of This Service

1. **Background Variability**
   - DALL-E 3 generates different backgrounds each time (inherent AI behavior)
   - Cannot guarantee identical background across multiple requests
   - Mitigation: Background cleaning ensures text areas are always suitable

2. **Processing Time**
   - DALL-E 3 generation: 10-30 seconds
   - Background removal (rembg): 5-10 seconds per image
   - Total: 20-50 seconds per request
   - Not suitable for real-time high-frequency generation

3. **Cost (Estimation)**
   - DALL-E 3: $0.040 - $0.080 per image
   - GPT-4o-mini Vision: $0.001 - $0.002 per image (OCR + detection)
   - rembg: Free (local processing)
   - Approximately $0.05 per generated image
   DALL-E 3: $0.040 - $0.080 per image
```
Standard 1024×1024: $0.040
Standard 1024×1792: $0.080
Source: OpenAI API Pricing
GPT-4o-mini Vision: $0.001 - $0.002 per image (untuk OCR + detection)

Input: $0.15 per 1M tokens
Image dikonversi jadi ~1000-2000 tokens per image
Estimasi: $0.0015 - $0.003 per image
Source: OpenAI API Pricing
rembg: Free (processing lokal)

Total estimasi: ~$0.041 - $0.083 per generated image (tergantung resolusi DALL-E yang dipilih)

Note: Estimasi $0.05 di README sedikit konservatif, aktualnya bisa sampai $0.083 untuk resolusi besar.
Link : https://platform.openai.com/docs/pricing
```
4. **Storage**
   - Local filesystem storage not scalable
   - No automatic cleanup of old images
   - Requires manual disk management
   - Migration to cloud storage (S3/GCS) recommended for production

5. **Language Support**
   - Hardcoded English promotional text
   - Requires code changes for other languages
   - Font support limited to Arial (included in Docker)

6. **Image Quality Dependencies**
   - Logo and product quality depends on input URLs
   - Low-resolution inputs produce low-quality outputs
   - No upscaling implemented

7. **Background Removal Accuracy**
   - rembg may struggle with complex backgrounds
   - Transparent objects (glass, water) may be partially removed
   - Fallback: uses original image if removal fails

8. **Concurrent Requests**
   - No queueing system
   - Heavy memory usage for parallel rembg processing
   - Recommended: max 2-3 concurrent requests

---

## Project Structure

```
backend_v2/
├── app/
│   ├── main.py                         # FastAPI application
│   ├── core/                           # Core configuration
│   │   ├── config.py                   # Environment settings
│   │   ├── dependencies.py             # Dependency injection
│   │   ├── exceptions.py               # Custom exceptions
│   │   └── logger.py                   # Structured logging
│   ├── api/                            # API routing
│   │   └── v1/
│   │       └── endpoints/
│   │           └── promo.py            # POST /generate-promo-image
│   ├── services/                       # Business logic
│   │   ├── image_processor.py          # Download, save, get URL
│   │   ├── image_generator.py          # DALL-E, Pillow, OCR
│   │   └── background_remover.py       # rembg integration
│   ├── utils/                          # Utilities
│   │   ├── prompt_templates.py         # DALL-E prompts
│   │   └── validators.py               # OCR parsing, aspect ratio
│   └── models/                         # Pydantic models
│       ├── api.py                      # PromoRequest, PromoResponse
│       └── ocr.py                      # OCRResult
├── static/
│   └── generated/                      # Generated images
├── tests/                              # Unit tests
├── Dockerfile                          # Multi-stage build
├── docker-compose.yml                  # Docker orchestration
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment template
├── README.md                           # This file
├── BACKGROUND_CLEANING_STRATEGY.md     # Technical documentation
└── LAYOUT_GUIDE.md                     # Layout specification
```

---

## License

This project is part of a technical assessment for The Business Tailor.

## Contact

For questions or issues, please contact kurniaanwarraif@gmail.com
