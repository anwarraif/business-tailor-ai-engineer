# Professional Layout Guide

This document explains the intelligent layout system that ensures promotional messages are visible and product placement doesn't cover important background elements.

## Layout Zones (Vertical Distribution)

```
┌─────────────────────────────────────────┐
│  0-5%:  Business Name (top-left)        │  ← HEADER ZONE
│         Logo (top-right)                 │
├─────────────────────────────────────────┤
│  8-20%: "Happy New Year 2026" (center)  │  ← TITLE ZONE
│                                          │
├─────────────────────────────────────────┤
│  25-30%: [Start of Product Zone]        │
│                                          │
│  35-55%: PRODUCT IMAGE                  │  ← PRODUCT ZONE
│          (Smart positioned, centered)   │     (Upper-middle, safe area)
│                                          │
│  60-65%: [End of Product Zone]          │
├─────────────────────────────────────────┤
│  70-75%: "50% DISCOUNT" (LARGE)         │  ← PROMO ZONE
│          [With black box background]    │     (Main focus area)
│                                          │
│  85-90%: "All Services / Products"      │
└─────────────────────────────────────────┘
```

## Smart Positioning Algorithm

### Product Placement
- **Default Position**: 35% from top (upper-middle zone)
- **Horizontal**: Always centered
- **Vertical**: Dynamic based on image size
  - If product height > 30% of canvas → move to 30% from top
  - Ensures product doesn't overlap with discount text (70% zone)

### Text Placement
1. **Business Name**: Top-left corner (5% from top)
2. **Logo**: Top-right corner (5% from top)
3. **Title ("Happy New Year 2026")**: 8% from top (above product)
4. **Discount ("50% DISCOUNT")**: 70% from top (below product)
5. **Subtitle**: Directly below discount (85-90% zone)

## Background Zone Requirements

### DALL-E 3 Prompt Constraints
The background is generated with specific zone requirements:

**CLEAN ZONES (must be minimal):**
- TOP 30% (0-30%): Minimal decorations, clear for title
- MIDDLE 30-60%: COMPLETELY EMPTY for product placement
- Product zone must not have busy patterns, numbers, or text shapes

**DECORATIVE ZONES (can have elements):**
- BOTTOM 65-100%: Sparkles, lights, effects allowed
- EDGES & CORNERS: Fireworks, bokeh, ribbons concentrated here
- FAR LEFT/RIGHT: Decorative elements

This ensures:
- Product never covers important background elements
- Text is always readable
- Background complements rather than competes with overlays

## Visual Hierarchy

```
PRIMARY FOCUS (70-85%):
└─ "50% DISCOUNT" (180px, gold, black box)

SECONDARY FOCUS (35-55%):
└─ Product Image (500x500 max, with shadow/glow)

TERTIARY FOCUS (8-20%):
└─ "Happy New Year 2026" (100px, white)

QUATERNARY ELEMENTS (0-5%):
├─ Business Name (70px, top-left)
└─ Logo (200x200, top-right)

SUPPORTING TEXT (85-90%):
└─ "All Services / Products" (65px, white)
```

## Design Principles

### 1. Non-Overlapping Zones
- Each element has dedicated vertical space
- No competition for attention
- Clear visual flow from top to bottom

### 2. Safe Spacing
- Minimum 5% gap between major elements
- Product zone: 30% reserved space
- Discount zone: 15% reserved space

### 3. Dynamic Adaptation
- Product size adapts to canvas
- Positioning adjusts if product too large
- Text boxes calculate dynamically

### 4. Background Intelligence
- DALL-E generates clean zones
- Decorative elements pushed to edges
- Center remains uncluttered

## Example Layout (9:16 aspect ratio)

**Canvas: 1024x1792 pixels**

```
Pixel Positions:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
0px     ┌─ Business Name & Logo
72px    │
        │
144px   ┌─ "Happy New Year 2026"
286px   │
        │
        │
537px   ┌─ Product Image (centered)
        │  Smart position: 35% = 627px
806px   │
        │
        │
1254px  ┌─ "50% DISCOUNT" (70% zone)
1524px  │  [Black box background]
        │
1613px  ┌─ "All Services / Products"
1792px  └─────────────────────────
```

## Configuration Values

```python
# Font Sizes (increased for visibility)
TITLE_FONT_SIZE: 100px       # Happy New Year 2026
DISCOUNT_FONT_SIZE: 180px    # 50% Discount (MAIN FOCUS)
SUBTITLE_FONT_SIZE: 65px     # All Services / Products
BUSINESS_NAME_FONT_SIZE: 70px

# Image Sizes
LOGO_SIZE: 200x200px
PRODUCT_MAX_SIZE: 500x500px

# Layout Positions (% of canvas height)
TITLE_POSITION: 8%           # Above product zone
PRODUCT_POSITION: 35%        # Smart positioned
DISCOUNT_POSITION: 70%       # Below product zone
SUBTITLE_POSITION: 85%       # Bottom section
```

## Text Visibility Enhancements

### Discount Text (Primary Focus)
- Semi-transparent black box (180 alpha)
- 30px padding around text
- 180px font size (VERY LARGE)
- Gold color (#FFD700)
- 6px shadow offset
- 5px black outline

### Other Text
- THICK black outline (5px)
- Multiple shadow layers (8 deep)
- White inner glow
- Ensures visibility on any background

## Testing Layout

To verify layout works correctly:

1. **Generate multiple images** with different themes
2. **Check product placement**: Should be at 35% (upper-middle)
3. **Verify text visibility**: All text must be readable
4. **Confirm no overlap**: Product shouldn't cover discount text
5. **Background check**: Center should be clean, decorations at edges

## Troubleshooting

**Problem**: Product covers discount text
- **Cause**: Product too large
- **Solution**: Reduce PRODUCT_MAX_SIZE or adjust discount position up

**Problem**: Title overlaps with product
- **Cause**: Title too low or product too high
- **Solution**: Move title to 5-8% or product to 40%

**Problem**: Background too busy in center
- **Cause**: DALL-E didn't follow zone instructions
- **Solution**: Regenerate with stronger prompt emphasis on clean center

**Problem**: Text not visible
- **Cause**: Insufficient contrast
- **Solution**: Increase outline thickness or add background box

## Future Enhancements

Potential improvements:
- AI-based background analysis to detect busy areas
- Adaptive positioning based on detected empty spaces
- Multiple product layout options (grid, carousel)
- Dynamic font sizing based on text length
- Color sampling from background for better harmony
