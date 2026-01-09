"""
Prompt templates for DALL-E 3 image generation.
"""

# STEP 1: Pure background generation (NO TEXT, NO NUMBERS whatsoever)
DALLE_BACKGROUND_PROMPT = """Generate a festive New Year celebration themed background image.

CRITICAL REQUIREMENTS:
═══════════════════════════════════════════════════════════════════
ABSOLUTELY NO TEXT, NO NUMBERS, NO LETTERS, NO TYPOGRAPHY, NO DIGITS
ABSOLUTELY NO YEAR NUMBERS (like 2026, 2025, 226, etc)
ABSOLUTELY NO LOGOS, NO PRODUCT IMAGES
═══════════════════════════════════════════════════════════════════

This is BACKGROUND ONLY - a blank canvas for overlays.

LAYOUT ZONES (leave empty for overlays):

TOP ZONE (0-15% height):
- Dark solid gradient or simple pattern
- NO decorative elements that could interfere with text/logo placement
- Clean, minimal, unobtrusive

CENTER ZONE (30-50% height):
- COMPLETELY CLEAR - this is for product image overlay
- Smooth, uniform background
- NO visual elements in this area
- Maximum empty space

BOTTOM ZONE (60-100% height):
- Dark solid gradient background
- NO decorative elements
- Clean area for text overlay
- High contrast solid color

VISUAL STYLE:
- Use abstract festive elements ONLY at far edges/corners
- Dark color palette: deep navy blue (#0a1128), charcoal (#2d2d2d)
- Extremely soft, out-of-focus bokeh lights at edges (if any)
- Low saturation, low brightness
- Smooth gradients from dark to darker
- Professional, elegant, subtle

FESTIVE THEME (New Year Celebration ONLY - NO YEAR MENTIONED):
- New Year celebration atmosphere with fireworks and lights
- Abstract representation only (blurred lights, soft gradients)
- Fireworks MUST be abstract shapes (no text, no numbers visible)
- Push ALL decorative elements to extreme edges/corners
- Use depth-of-field blur - background elements completely out of focus
- Decorative elements must be TINY and DISTANT
- DO NOT attempt to write or show any year number
- Celebration atmosphere WITHOUT any text or numbers

CRITICAL RULES (REPEAT):
═══════════════════════════════════════════════════════════════════
NEVER include: text, numbers, letters, words, typography, digits, years
NEVER write: 2026, 2025, 2024, 226, or any year number
NEVER include: logos, brands, product images
NEVER include: busy patterns in center/bottom zones
═══════════════════════════════════════════════════════════════════

Think of this as a professional photo backdrop - completely clean and ready for overlay work.
The year "2026" will be added separately via text overlay - DO NOT include any numbers.

Quality: High resolution, professional, minimal
Dimensions: {width}x{height} pixels
Aspect Ratio: {aspect_ratio}
Style: Clean backdrop, abstract festive atmosphere, NO TEXT OR NUMBERS
"""

# OCR prompt to detect unwanted text in DALL-E generated background
BACKGROUND_TEXT_DETECTION_PROMPT = """Analyze this background image and check if it contains ANY text, numbers, letters, or typography.

This should be a CLEAN background with NO TEXT whatsoever.

Please answer:
1. Does this image contain ANY visible text, numbers, letters, or typography? (YES/NO)
2. If YES, list ALL text/numbers you can see
3. Describe where the text is located (top/center/bottom, left/right)

Be very strict - even partial letters, numbers, or words should be reported.
"""

# OCR validation prompt for GPT-4o-mini Vision (final composed image)
OCR_VALIDATION_PROMPT = """Analyze this promotional image and extract ALL text you can see.

Required texts that MUST be present (exact match, case-insensitive):
1. "Happy New Year 2026" - must be complete, no typos
2. "50% Discount" - must be exact
3. "All Services" OR "All Products" - at least one must be present

Layout validation:
- Logo should be visible in top-right area
- Product image should be visible in center
- Business name should be visible in top-left area

Please provide:
1. List all text you can read from the image (word by word)
2. Confirm if "Happy New Year 2026" is present (yes/no)
3. Confirm if "50% Discount" is present (yes/no)
4. Confirm if "All Services" or "All Products" is present (yes/no)
5. Describe the layout: where is the logo, product, and text positioned?

Be very strict - even small typos like "Happ New Year" or "50 Discount" are failures.
"""

# Alternative background prompts for retry variations
ALTERNATIVE_PROMPTS = [
    "Elegant New Year 2026 celebration background with gold confetti, champagne bubbles, and sparkling lights. Professional commercial design, clear central space. NO TEXT.",
    "Luxury New Year 2026 theme with fireworks display, golden hour lighting, bokeh effects. Modern minimalist design with clear placement areas. NO TEXT.",
    "Festive New Year 2026 background featuring elegant gold patterns, celebration elements, and dramatic lighting. Premium quality, commercial use. NO TEXT."
]
