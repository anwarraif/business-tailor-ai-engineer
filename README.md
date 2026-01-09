# AI Image Generation Service - Take Home Test

This repository contains two different approaches to solve the AI Engineer Take Home Test for generating New Year 2026 promotional images.

## Project Structure

```
business-tailor-ai-engineer/
├── code/
│   ├── backend/          # Solution 1: Pure Image Composition
│   └── backend_v2/       # Solution 2: Hybrid AI Generation
├── Take_Home_Test_(AI_Engineer).pdf
└── README.md (this file)
```

---

## Solution Overview

### Solution 1: Image Composition (backend/)

**Approach:** Pure image manipulation without AI-generated backgrounds

**Directory:** `code/backend/`

**Port:** 8000

**Method:**
- Manual background image composition
- Pillow (PIL) for all text and image overlays
- No AI-generated backgrounds
- Pre-designed background templates or solid colors

**Pros:**
- 100% text accuracy (no AI typos)
- Fast generation (< 5 seconds)
- Low cost (no API fees)
- Simple and predictable

**Cons:**
- Limited visual variety
- No festive AI-generated backgrounds
- Requires pre-designed templates
- Less impressive aesthetically

**Tech Stack:**
- Python 3.12
- FastAPI
- Pillow (PIL)
- Docker

---

### Solution 2: Hybrid AI Generation (backend_v2/) - RECOMMENDED

**Approach:** AI-generated backgrounds with precise text/image overlay

**Directory:** `code/backend_v2/`

**Port:** 8001

**Method:**
1. **DALL-E 3** generates festive New Year 2026 backgrounds (pure decoration, NO text)
2. **GPT-4o-mini Vision** detects and cleans unwanted AI-generated text automatically
3. **rembg** removes backgrounds from logo and product for clean object extraction
4. **Pillow** overlays text and images with pixel-perfect positioning

**Detailed Workflow:**

**Step 1: Pure Background Generation**
- DALL-E 3 creates festive background with strict "NO TEXT" prompts
- Dark, elegant New Year 2026 theme (fireworks, bokeh lights, gradients)
- Clean zones reserved for overlays (top 0-15%, center 30-50%, bottom 60-100%)

**Step 2: Background Text Detection & Cleaning**
- GPT-4o-mini Vision scans for unwanted text/numbers in background
- If detected: automatic cleaning via blur + darkening + gradient overlay
- Fast cleaning (< 1 second) vs regeneration (10-30 seconds)

**Step 3: Object Extraction**
- rembg removes backgrounds from logo and product images
- Creates clean transparent PNG objects with alpha matting
- Trim edges and add padding (logo: 5px, product: 10px)

**Step 4: Precise Composition**
- Pillow overlays with percentage-based positioning:
  - **TOP (10-15%)**: Business name (left), Logo (right, max 8% width)
  - **CENTER (37.5%)**: Product with subtle shadow
  - **BOTTOM (70-95%)**: Promotional text grouped with dark box background

**Pros:**
- Beautiful AI-generated festive backgrounds
- 100% text accuracy (Pillow rendering, not AI)
- Clean object extraction (no messy backgrounds)
- Professional appearance
- Consistent layout across all aspect ratios
- Production-ready architecture (hexagonal, async, CORS, rate limiting)
- Automatic background cleaning

**Cons:**
- Higher complexity
- Slower generation (20-50 seconds)
- Requires OpenAI API key

**Tech Stack:**
- Python 3.12
- FastAPI (async/await)
- DALL-E 3 (background generation)
- GPT-4o-mini Vision (text detection & OCR validation)
- rembg (background removal)
- Pillow (PIL) (text/image overlay)
- Docker + Docker Compose

---

## Comparison Table

| Feature | Solution 1 (backend/) | Solution 2 (backend_v2/) |
|---------|----------------------|--------------------------|
| **Approach** | Pure Image Composition | Hybrid AI + Composition |
| **Background** | Pre-designed/Solid Colors | AI-Generated (DALL-E 3) |
| **Text Accuracy** | 100% (Pillow) | 100% (Pillow) |
| **Object Extraction** | No | Yes (rembg) |
| **Background Cleaning** | N/A | Yes (GPT-4o Vision) |
| **Visual Quality** | Basic | Professional + Festive |
| **Generation Time** | < 5 seconds | 20-50 seconds |
| **API Dependencies** | None | OpenAI API |
| **Complexity** | Low | Medium-High |
| **Port** | 8000 | 8001 |
| **Recommended For** | Budget/Speed | Production/Quality |

---

## Quick Start

### Solution 1 (backend/) - Image Composition

```bash
cd code/backend
docker-compose up --build
```

Access at: **http://localhost:8000/docs**

### Solution 2 (backend_v2/) - Hybrid AI Generation (RECOMMENDED)

```bash
cd code/backend_v2

# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here

# Start service
docker-compose up --build
```

Access at: **http://localhost:8001/docs**

---

## API Specification

Both solutions implement the same API specification from the test requirements.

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
- `aspect_ratio` (string, required): "9:16", "1:1", "16:9", or "4:3"
- `return_layers` (boolean, optional): Return layered images separately (default: false)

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

---

## Image Requirements

All requirements from the PDF test are satisfied by both solutions:

### 1. Theme & Content
- **Theme**: New Year 2026
- **Type**: Promotional image
- **Discount content**: "50% Discount", "All Services / Products"

### 2. Text Accuracy
**Required texts (exact, no typos):**
- "Happy New Year 2026"
- "50% Discount"
- "All Services / Products"

**Text requirements:**
- **No typos**: Guaranteed via Pillow rendering (not AI-generated)
- **Clearly readable**: High contrast, thick outline, appropriate font sizes
- **Not cropped**: Percentage-based positioning ensures all text visible

### 3. Layout
- **Business logo**: Top-right corner (max 8% of image width)
- **Business name**: Top-left corner
- **Product image**: Centered at 37.5% from top
- **Aspect Ratio**: Correct based on input (9:16, 1:1, 16:9, 4:3)

---

## Solution 2 (backend_v2/) - Key Features

### How We Ensure Text Accuracy (No Typos)

**Problem:** AI image generators produce unreliable text with typos, misspellings, and hallucinations.

**Solution:** Never let AI generate text. Use hardcoded strings with Pillow rendering.

**Implementation:**
```python
# Exact strings in code (no AI involvement)
text_ny = "Happy New Year 2026"
text_discount = "50% DISCOUNT"
text_services = "All Services & Products"

# Render with Pillow (deterministic, exact)
draw.text(position, text_ny, font=font_large, fill="gold")
```

**Result:** 100% text accuracy, zero typos, no AI hallucination.

### How Layout Consistency is Achieved

**Challenge:** Different aspect ratios need consistent visual hierarchy.

**Solution:** Percentage-based positioning (not fixed pixels).

**Implementation:**
```python
# Positions scale with image dimensions
business_pos = (int(width * 0.05), int(height * 0.10))  # 5% left, 10% top
logo_max_size = int(width * 0.08)  # Max 8% of width
product_center_y = int(height * 0.375)  # 37.5% from top
text_block_start = int(height * 0.70)  # 70% from top

# Font sizes proportional to image height
font_discount = int(height * 0.12)  # 12% of height - HUGE
font_large = int(height * 0.09)     # 9% of height
font_medium = int(height * 0.06)    # 6% of height
```

**Result:** Same visual hierarchy across all aspect ratios (9:16, 1:1, 16:9, 4:3).

### Prompt & Image Generation Strategy

**Overall Strategy:** Hybrid approach separating background (AI) from content (Pillow)

**Step 1: DALL-E 3 Background (NO TEXT)**
```
Generate a New Year 2026 themed background image.

CRITICAL REQUIREMENTS:
ABSOLUTELY NO TEXT, NO NUMBERS, NO LETTERS, NO TYPOGRAPHY
ABSOLUTELY NO LOGOS, NO PRODUCT IMAGES

LAYOUT ZONES:
- TOP (0-15%): Dark gradient, clean area
- CENTER (30-50%): COMPLETELY CLEAR for product
- BOTTOM (60-100%): Dark gradient for text

VISUAL STYLE:
- Dark palette (navy blue, charcoal)
- Abstract festive elements at edges only
- Soft bokeh lights, low contrast
- Professional backdrop style
```

**Why this works:**
- Background is pure decoration
- No risk of AI-generated typos
- Clean zones for precise overlay

**Step 2: Automatic Background Cleaning**
- Detect unwanted text with GPT-4o-mini Vision
- If found: apply blur + darkening + gradient
- Fast (< 1 second) without regeneration

**Step 3: Object Extraction with rembg**
- Remove backgrounds from logo and product
- Trim transparent edges
- Add padding for professional appearance

**Step 4: Precise Overlay with Pillow**
- Percentage-based positioning
- Hardcoded text strings (100% accurate)
- Thick outlines for visibility
- Semi-transparent dark box behind text

### Design Decisions and Trade-offs

**1. Hybrid Approach (DALL-E 3 + Pillow)**
- Decision: Use AI only for backgrounds, Pillow for text/images
- Rationale: AI excels at backgrounds, Pillow guarantees accuracy
- Trade-off: More complex vs 100% text accuracy

**2. Background Cleaning**
- Decision: Automatically detect and clean unwanted AI text
- Rationale: Even strict prompts sometimes fail

**3. Object Extraction (rembg)**
- Decision: Remove backgrounds from logo/product
- Rationale: Clean objects look professional
- Trade-off: Slower processing vs professional appearance

**4. Percentage-Based Positioning**
- Decision: Use percentages instead of fixed pixels
- Rationale: Works across all aspect ratios
- Trade-off: Slightly complex vs consistency

**5. Local Storage**
- Decision: Store images locally
- Rationale: Simple deployment, easy development
- Trade-off: Not scalable vs simplicity (migration path to S3 available)

---

## Limitations

### Solution 1 (backend/)
- Limited visual variety (no AI backgrounds)
- Basic aesthetics
- Requires manual template creation

### Solution 2 (backend_v2/)

**1. Background Variability**
- DALL-E generates different backgrounds each time
- Cannot guarantee identical background across requests
- Mitigation: Background cleaning ensures text areas always suitable

**2. Processing Time**
- DALL-E 3: 10-30 seconds
- rembg: 5-10 seconds per image
- Total: 20-50 seconds per request

**3. Cost**
- DALL-E 3: $0.040 - $0.080 per image
- GPT-4o-mini Vision: $0.001 - $0.002 per image
- Total: ~$0.05 per generated image (estimation)

**4. Storage**
- Local filesystem not scalable
- No automatic cleanup
- Migration to S3/GCS recommended for production

**5. Language Support**
- Hardcoded English text
- Requires code changes for other languages

**6. Concurrent Requests**
- No queueing system
- Heavy memory usage (rembg)
- Recommended: max 2-3 concurrent requests

---

## Documentation

### Solution 1 (backend/)
- [backend/README.md](code/backend/README.md) - Setup and usage instructions

### Solution 2 (backend_v2/)
- [backend_v2/README.md](code/backend_v2/README.md) - Comprehensive documentation
- [backend_v2/BACKGROUND_CLEANING_STRATEGY.md](code/backend_v2/BACKGROUND_CLEANING_STRATEGY.md) - Text detection details
- [backend_v2/LAYOUT_GUIDE.md](code/backend_v2/LAYOUT_GUIDE.md) - Visual layout specification

---

## Recommendation

**For Production Use:** Solution 2 (backend_v2/)

**Reasons:**
1. Beautiful AI-generated festive backgrounds
2. Professional appearance with clean object extraction
3. 100% text accuracy (same as Solution 1)
4. Production-ready architecture
5. Automatic background cleaning
6. Consistent layout across aspect ratios

**Trade-off:** Higher cost and slower generation, but significantly better visual quality.

---

## License

This project is part of a technical assessment for The Business Tailor.

## Contact

For questions or issues, please contact kurniaanwarraif@gmail.com
