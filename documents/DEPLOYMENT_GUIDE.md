# Deployment Guide - New Year 2026 Promo Image Generator

This guide covers deployment scenarios from local development to production.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Production Deployment](#production-deployment)
4. [Environment Configuration](#environment-configuration)
5. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Local Development

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- OpenAI API key with DALL-E 3 access

### Setup Steps

1. **Navigate to project directory**
   ```bash
   cd code/backend
   ```

2. **Create virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   # Copy example env file
   cp .env.example .env

   # Edit .env file and add your OpenAI API key
   # Windows: notepad .env
   # macOS/Linux: nano .env
   ```

   Add this line to `.env`:
   ```
   OPENAI_API_KEY=sk-your-actual-openai-api-key-here
   ```

5. **Run the application**
   ```bash
   # Option 1: Direct execution
   python main.py

   # Option 2: Using uvicorn with auto-reload
   uvicorn main:app --reload --host 0.0.0.0 --port 8000

   # Option 3: With custom port
   uvicorn main:app --reload --port 8001
   ```

6. **Verify deployment**
   ```bash
   # Open browser and visit:
   # http://localhost:8000/docs
   # http://localhost:8000/health

   # Or use curl
   curl http://localhost:8000/health
   ```

7. **Test the API**
   ```bash
   # In a new terminal (keep the server running)
   python test_api.py
   ```

### Development Tips

- Use `--reload` flag for auto-restart on code changes
- Check `app.log` for detailed logs
- Generated images are in `generated_images/` directory
- Use interactive docs at `/docs` for easy testing

---

## Docker Deployment

### Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- OpenAI API key

### Option 1: Docker Compose (Recommended)

1. **Navigate to project directory**
   ```bash
   cd code/backend
   ```

2. **Configure environment**
   ```bash
   # Create .env file with your API key
   echo "OPENAI_API_KEY=sk-your-key-here" > .env
   ```

3. **Build and run**
   ```bash
   # Build and start in detached mode
   docker-compose up -d

   # View logs
   docker-compose logs -f

   # Stop with Ctrl+C or:
   docker-compose down
   ```

4. **Verify deployment**
   ```bash
   # Check container status
   docker-compose ps

   # Check health
   curl http://localhost:8000/health

   # View logs
   docker-compose logs api
   ```

### Option 2: Docker CLI

1. **Build image**
   ```bash
   cd code/backend
   docker build -t promo-image-generator:latest .
   ```

2. **Run container**
   ```bash
   docker run -d \
     --name promo-api \
     -p 8000:8000 \
     -e OPENAI_API_KEY=sk-your-key-here \
     -v $(pwd)/generated_images:/app/generated_images \
     promo-image-generator:latest
   ```

3. **Manage container**
   ```bash
   # View logs
   docker logs -f promo-api

   # Stop container
   docker stop promo-api

   # Start container
   docker start promo-api

   # Remove container
   docker rm promo-api
   ```

### Docker Commands Reference

```bash
# Build
docker-compose build              # Build images
docker-compose build --no-cache   # Rebuild from scratch

# Run
docker-compose up                 # Run in foreground
docker-compose up -d              # Run in background
docker-compose up --build         # Build and run

# Stop
docker-compose stop               # Stop containers
docker-compose down               # Stop and remove containers
docker-compose down -v            # Stop, remove containers and volumes

# Logs
docker-compose logs               # View all logs
docker-compose logs -f            # Follow logs
docker-compose logs api           # Logs for api service

# Execute commands
docker-compose exec api bash      # Open shell in container
docker-compose exec api python test_api.py  # Run test inside container
```

---

## Production Deployment

### Cloud Deployment Options

#### Option 1: AWS ECS (Elastic Container Service)

1. **Push Docker image to ECR**
   ```bash
   # Authenticate Docker to ECR
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

   # Tag image
   docker tag promo-image-generator:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/promo-generator:latest

   # Push image
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/promo-generator:latest
   ```

2. **Create ECS task definition**
   - Container port: 8000
   - Environment variable: OPENAI_API_KEY
   - Mount EFS volume for generated_images
   - Memory: 2GB minimum
   - CPU: 1 vCPU minimum

3. **Setup Application Load Balancer**
   - Target group port: 8000
   - Health check path: /health
   - Health check interval: 30s

4. **Configure auto-scaling**
   - Min instances: 1
   - Max instances: 10
   - Scale on CPU > 70%

#### Option 2: Google Cloud Run

1. **Build and push to GCR**
   ```bash
   # Build for Cloud Run
   gcloud builds submit --tag gcr.io/<project-id>/promo-generator

   # Or push existing image
   docker tag promo-image-generator:latest gcr.io/<project-id>/promo-generator
   docker push gcr.io/<project-id>/promo-generator
   ```

2. **Deploy to Cloud Run**
   ```bash
   gcloud run deploy promo-generator \
     --image gcr.io/<project-id>/promo-generator \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars OPENAI_API_KEY=sk-your-key \
     --memory 2Gi \
     --timeout 300s \
     --max-instances 10
   ```

3. **Configure custom domain** (optional)
   ```bash
   gcloud run domain-mappings create \
     --service promo-generator \
     --domain api.example.com
   ```

#### Option 3: DigitalOcean App Platform

1. **Create `app.yaml`**
   ```yaml
   name: promo-generator
   services:
   - name: api
     dockerfile_path: code/backend/Dockerfile
     github:
       repo: your-username/your-repo
       branch: main
       deploy_on_push: true
     envs:
     - key: OPENAI_API_KEY
       value: ${OPENAI_API_KEY}
     instance_count: 1
     instance_size_slug: professional-xs
     http_port: 8000
     routes:
     - path: /
   ```

2. **Deploy**
   ```bash
   doctl apps create --spec app.yaml
   ```

#### Option 4: Kubernetes (K8s)

1. **Create deployment.yaml**
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: promo-generator
   spec:
     replicas: 3
     selector:
       matchLabels:
         app: promo-generator
     template:
       metadata:
         labels:
           app: promo-generator
       spec:
         containers:
         - name: api
           image: your-registry/promo-generator:latest
           ports:
           - containerPort: 8000
           env:
           - name: OPENAI_API_KEY
             valueFrom:
               secretKeyRef:
                 name: openai-secret
                 key: api-key
           resources:
             requests:
               memory: "1Gi"
               cpu: "500m"
             limits:
               memory: "2Gi"
               cpu: "1000m"
   ```

2. **Create service.yaml**
   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: promo-generator-service
   spec:
     selector:
       app: promo-generator
     ports:
     - protocol: TCP
       port: 80
       targetPort: 8000
     type: LoadBalancer
   ```

3. **Deploy**
   ```bash
   kubectl create secret generic openai-secret --from-literal=api-key=sk-your-key
   kubectl apply -f deployment.yaml
   kubectl apply -f service.yaml
   ```

---

## Environment Configuration

### Required Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key for DALL-E 3 | - | ✅ Yes |
| `DALLE_MODEL` | DALL-E model version | `dall-e-3` | No |
| `DALLE_QUALITY` | Image quality (standard/hd) | `hd` | No |
| `OUTPUT_DIR` | Directory for generated images | `generated_images` | No |
| `BASE_URL` | Base URL for image links | `http://localhost:8000` | No |

### Optional Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `FONT_PATH` | Path to custom font file | System font |
| `TITLE_FONT_SIZE` | Font size for title | 80 |
| `DISCOUNT_FONT_SIZE` | Font size for discount | 120 |
| `SUBTITLE_FONT_SIZE` | Font size for subtitle | 50 |
| `BUSINESS_NAME_FONT_SIZE` | Font size for business name | 60 |

### Production Environment Example

```bash
# .env for production
OPENAI_API_KEY=sk-prod-key-here
DALLE_MODEL=dall-e-3
DALLE_QUALITY=hd
OUTPUT_DIR=/data/generated_images
BASE_URL=https://api.example.com
FONT_PATH=/app/fonts/Arial-Bold.ttf
```

---

## Monitoring & Maintenance

### Health Checks

**Endpoint**: `GET /health`

```json
{
  "status": "healthy",
  "openai_key_configured": true,
  "output_dir": "generated_images",
  "output_dir_exists": true
}
```

**Use in:**
- Docker health checks
- Load balancer health checks
- Kubernetes liveness probes

### Logging

**Log Files:**
- `app.log` - Application logs
- stdout/stderr - Console output

**Log Levels:**
- INFO - Normal operations
- WARNING - Potential issues
- ERROR - Errors requiring attention

**Monitoring Logs:**
```bash
# Local
tail -f app.log

# Docker
docker-compose logs -f api

# Kubernetes
kubectl logs -f deployment/promo-generator
```

### Performance Metrics

**Key Metrics to Monitor:**

1. **Response Time**
   - Target: 20-40 seconds per request
   - Alert if: > 60 seconds

2. **Error Rate**
   - Target: < 1%
   - Alert if: > 5%

3. **DALL-E API Costs**
   - Standard (1024x1024): $0.040/image
   - HD (1024x1792): $0.080/image
   - Monitor daily spend

4. **Storage Usage**
   - Monitor `generated_images/` directory size
   - Implement cleanup for old images

5. **Memory Usage**
   - Typical: 500MB-1GB
   - Alert if: > 2GB

6. **CPU Usage**
   - During generation: 30-50%
   - Idle: < 10%

### Maintenance Tasks

**Daily:**
- Check error logs
- Monitor API costs
- Verify health endpoint

**Weekly:**
- Review generated images quality
- Clean up old images
- Check disk space

**Monthly:**
- Update dependencies
- Review and optimize DALL-E prompts
- Analyze usage patterns

### Backup Strategy

**What to Backup:**
- Application code (in git)
- Environment configuration (.env)
- Generated images (if needed for business)

**What NOT to Backup:**
- Python cache (__pycache__)
- Log files (rotate instead)
- Virtual environment (recreate)

### Scaling Considerations

**Vertical Scaling (Bigger Server):**
- Increase memory for more concurrent requests
- Increase CPU for faster image processing

**Horizontal Scaling (More Servers):**
- Use shared storage (S3, GCS) for images
- Load balancer to distribute traffic
- Session affinity not required

**Cost Optimization:**
- Cache popular backgrounds
- Implement rate limiting
- Use webhooks for async processing
- Consider DALL-E 2 for lower costs

---

## Troubleshooting

### Common Issues

**1. API returns 500 error**
```bash
# Check logs
docker-compose logs api | tail -50

# Common causes:
# - Invalid OpenAI API key
# - Network issues
# - Insufficient disk space
```

**2. Slow response times**
```bash
# Check system resources
docker stats

# Possible solutions:
# - Increase container memory
# - Check network connectivity
# - Verify DALL-E API status
```

**3. Images not accessible**
```bash
# Verify static file mount
ls -la generated_images/final/

# Check permissions
chmod -R 755 generated_images/

# Verify URL configuration
echo $BASE_URL
```

**4. Container won't start**
```bash
# Check container logs
docker-compose logs

# Rebuild without cache
docker-compose build --no-cache
docker-compose up -d
```

---

## Security Checklist

- [ ] API key stored securely (secrets manager in production)
- [ ] HTTPS enabled for production
- [ ] Rate limiting implemented
- [ ] Input validation active
- [ ] CORS configured appropriately
- [ ] Error messages don't expose sensitive info
- [ ] Log files don't contain API keys
- [ ] File upload limits set
- [ ] Docker containers run as non-root user
- [ ] Regular security updates applied

---

## Support

For issues or questions:
1. Check the logs first
2. Review README.md and this guide
3. Test with the test suite: `python test_api.py`
4. Verify health endpoint: `curl http://localhost:8000/health`

---

**Last Updated**: January 2026
