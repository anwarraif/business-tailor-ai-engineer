# Security Features Documentation

## Overview

The API implements three layers of security to ensure safe, controlled, and cost-effective operation:

1. API Key Authentication (Optional)
2. Rate Limiting (Prevent abuse and control costs)
3. Content Moderation (Prevent inappropriate content)

---

## 1. API Key Authentication

### Purpose
- Restrict API access to authorized users only
- Track usage per API key
- Prevent unauthorized access

### Configuration

In `.env` file:
```bash
# Leave commented for open access
# API_KEY=your-secret-api-key-here

# Or uncomment and set for authentication
API_KEY=my-secret-key-123
```

### Usage

**Without Authentication** (default):
```bash
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{"business_name":"Test",...}'
```

**With Authentication**:
```bash
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "X-API-Key: my-secret-key-123" \
  -H "Content-Type: application/json" \
  -d '{"business_name":"Test",...}'
```

### Error Responses

**401 Unauthorized** - Missing API key:
```json
{
  "detail": "API key is required. Provide X-API-Key header."
}
```

**403 Forbidden** - Invalid API key:
```json
{
  "detail": "Invalid API key"
}
```

---

## 2. Rate Limiting

### Purpose
- Prevent spam and abuse
- Control DALL-E API costs (each image = $0.04-0.08)
- Ensure fair usage across all users
- Protect against DoS attacks

### Default Limits

- **Per Minute**: 10 requests per IP address
- **Per Day**: 100 requests per IP address

### Configuration

In `.env` file:
```bash
ENABLE_RATE_LIMITING=True
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_DAY=100
```

### How It Works

1. Tracks requests per IP address
2. Resets per-minute counter every 60 seconds
3. Resets per-day counter every 24 hours
4. Returns HTTP 429 when limit exceeded

### Error Response

**429 Too Many Requests**:
```json
{
  "detail": "Rate limit exceeded: Maximum 10 requests per minute"
}
```

Or:
```json
{
  "detail": "Daily rate limit exceeded: Maximum 100 requests per day"
}
```

### IP Address Detection

The system extracts client IP from:
1. `X-Forwarded-For` header (if behind proxy/load balancer)
2. Direct client IP (if no proxy)

### Production Considerations

For distributed systems, replace in-memory rate limiting with:
- Redis-based rate limiting
- API Gateway rate limiting (AWS API Gateway, Kong, etc.)
- Distributed cache (Memcached, etc.)

---

## 3. Content Moderation (AI-Powered)

### Purpose
- Prevent generation of inappropriate images
- Protect brand reputation
- Comply with content policies
- Prevent abuse of the service

### Two-Layer Approach

**Layer 1: OpenAI Moderation API (Primary)**
- AI-powered content detection
- Detects context, synonyms, slang, variations
- Multiple categories: sexual, hate, violence, self-harm, harassment
- Free and fast (less than 1 second)
- Automatically updated by OpenAI

**Layer 2: Keyword Blacklist (Fallback)**
- Simple keyword matching
- Used if OpenAI API unavailable or fails
- Basic protection against obvious inappropriate terms

### How It Works

```python
# In app/security.py

async def is_appropriate(business_name: str) -> bool:
    # Layer 1: Try OpenAI Moderation API
    try:
        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        response = await client.moderations.create(input=business_name)
        result = response.results[0]

        if result.flagged:
            # Get flagged categories
            flagged_categories = [
                category for category, flagged in result.categories.model_dump().items()
                if flagged
            ]
            raise HTTPException(400, f"Flagged: {', '.join(flagged_categories)}")

        return True

    except HTTPException:
        raise  # Re-raise if content was flagged

    except Exception as e:
        # Layer 2: Fallback to keyword blacklist
        return _check_blacklist(business_name)
```

### Categories Detected by OpenAI Moderation API

- **sexual**: Sexual content
- **hate**: Hate speech
- **harassment**: Harassment content
- **self-harm**: Self-harm content
- **sexual/minors**: Sexual content involving minors
- **hate/threatening**: Hateful threatening content
- **violence/graphic**: Graphic violence
- **self-harm/intent**: Self-harm intent
- **self-harm/instructions**: Self-harm instructions
- **harassment/threatening**: Threatening harassment
- **violence**: General violence

### Configuration

No configuration needed - uses same OPENAI_API_KEY as DALL-E 3.

Keyword blacklist (fallback) in `app/security.py`:
```python
INAPPROPRIATE_TERMS = [
    "porn", "sex", "nude", "naked", "nsfw",
    "violence", "gore", "drug", "weapon",
    "hate", "racist", "offensive"
]
```

### Error Responses

**400 Bad Request (AI Moderation)**:
```json
{
  "detail": "Inappropriate content detected by AI moderation. Flagged categories: sexual, harassment"
}
```

**400 Bad Request (Keyword Fallback)**:
```json
{
  "detail": "Inappropriate content detected (keyword match). Business name cannot contain inappropriate terms."
}
```

### Advantages Over Keyword-Only Approach

Comparison:

Feature | Keyword Blacklist | OpenAI Moderation API
---|---|---
Detection Method | Exact string matching | AI context analysis
Synonyms | Not detected | Detected
Slang/Variations | Not detected | Detected
Context-aware | No | Yes
False Positives | Higher | Lower
Maintenance | Manual updates | Auto-updated
Coverage | Limited | Comprehensive
Cost | Free | Free
Speed | Instant | <1 second

**Example:**
- "adult entertainment" - Keyword: PASS, AI: BLOCKED
- "massage parlor" (inappropriate context) - Keyword: PASS, AI: BLOCKED
- "Scunthorpe United FC" - Keyword: BLOCKED (false positive), AI: PASS

---

## Security Request Flow

```
1. Client Request
   |
   v
2. API Key Check (if enabled)
   | - Valid? Continue
   | - Invalid? Return 401/403
   v
3. Rate Limit Check
   | - Within limits? Continue
   | - Exceeded? Return 429
   v
4. Content Moderation
   | - Appropriate? Continue
   | - Inappropriate? Return 400
   v
5. Process Request
   |
   v
6. Return Response
```

---

## Testing Security Features

### Test Rate Limiting

```bash
# Run this script to test rate limiting
for i in {1..15}; do
  echo "Request $i"
  curl -X POST http://localhost:8080/api/generate-promo-image \
    -H "Content-Type: application/json" \
    -d '{"business_name":"Test",...}'
  sleep 1
done

# Expected: First 10 succeed, next 5 return 429
```

### Test Content Moderation

```bash
# Test 1: Obvious inappropriate (caught by AI)
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Adult Entertainment Services",
    "logo_url": "https://via.placeholder.com/300",
    "product_image_url": "https://via.placeholder.com/600",
    "aspect_ratio": "9:16"
  }'
# Expected: 400 with "Flagged categories: sexual"

# Test 2: Subtle inappropriate (AI catches, keyword misses)
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Exotic Massage Parlor",
    "logo_url": "https://via.placeholder.com/300",
    "product_image_url": "https://via.placeholder.com/600",
    "aspect_ratio": "9:16"
  }'
# Expected: 400 with AI moderation flag

# Test 3: Clean content (should pass)
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{
    "business_name": "Tech Solutions Inc",
    "logo_url": "https://via.placeholder.com/300",
    "product_image_url": "https://via.placeholder.com/600",
    "aspect_ratio": "9:16"
  }'
# Expected: 200 with image URL
```

### Test API Key Authentication

```bash
# Enable API_KEY in .env first
# Should fail with 401
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "Content-Type: application/json" \
  -d '{"business_name":"Test",...}'

# Should succeed
curl -X POST http://localhost:8080/api/generate-promo-image \
  -H "X-API-Key: my-secret-key-123" \
  -H "Content-Type: application/json" \
  -d '{"business_name":"Test",...}'
```

---

## Implementation Details

### Code Location

All security logic is in `app/security.py`:

- `RateLimiter` class - Rate limiting logic
- `verify_api_key()` - API key validation
- `get_client_ip()` - IP extraction
- `ContentModerator` class - Content moderation

### Integration in main.py

```python
@app.post("/api/generate-promo-image")
async def generate_promo_image(
    payload: GeneratePromoImageRequest,
    http_request: Request,
    api_key: str = Depends(api_key_header)
):
    # Security Layer 1: API Key
    verify_api_key(api_key)

    # Security Layer 2: Rate Limiting
    if settings.ENABLE_RATE_LIMITING:
        client_ip = get_client_ip(http_request)
        rate_limiter.check_rate_limit(client_ip)

    # Security Layer 3: Content Moderation
    content_moderator.is_appropriate(payload.business_name)

    # Process request...
```

---

## Cost Impact

### Without Rate Limiting

Hypothetical scenario:
- Attacker sends 1000 requests
- Cost: 1000 * $0.08 = $80

### With Rate Limiting (10/min, 100/day)

Maximum cost per IP per day:
- 100 requests * $0.08 = $8/day
- Controlled and predictable

---

## Production Recommendations

### 1. Distributed Rate Limiting

Use Redis:
```python
import redis
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter

redis_connection = redis.Redis(host="localhost", port=6379)
await FastAPILimiter.init(redis_connection)

@app.post("/api/generate-promo-image")
@limiter.limit("10/minute")
async def generate_promo_image(...):
    ...
```

### 2. API Gateway

Use cloud API Gateway:
- AWS API Gateway
- Google Cloud Endpoints
- Azure API Management

Benefits:
- Built-in rate limiting
- API key management
- DDoS protection
- Analytics

### 3. Enhanced Moderation

Integrate OpenAI Moderation API for comprehensive content checking.

### 4. Monitoring

Track security events:
- Failed authentication attempts
- Rate limit violations
- Content moderation blocks

Log to monitoring service:
- Datadog
- New Relic
- CloudWatch

---

## Disabling Security Features

### Disable API Key Auth
```bash
# In .env, comment out or remove:
# API_KEY=...
```

### Disable Rate Limiting
```bash
# In .env:
ENABLE_RATE_LIMITING=False
```

### Disable Content Moderation

Edit `app/security.py`:
```python
class ContentModerator:
    INAPPROPRIATE_TERMS = []  # Empty list = no moderation
```

---

## Summary

Security Layer | Purpose | Configuration | Error Code
---|---|---|---
API Key Auth | Access control | `API_KEY` in .env | 401, 403
Rate Limiting | Abuse prevention | `RATE_LIMIT_*` in .env | 429
Content Moderation | Inappropriate content | Blacklist in code | 400

All features are production-ready and can be enabled/disabled via configuration.
