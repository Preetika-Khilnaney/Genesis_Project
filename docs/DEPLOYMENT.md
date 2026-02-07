# ArthaIQ Frontend - Deployment Guide

## Overview

This guide covers deployment of the integrated ArthaIQ frontend system, which includes:

1. **FastAPI Backend** - Python API server with quantum decision pipeline
2. **React Frontend** - Next.js web application for user interface
3. **Nginx Reverse Proxy** - Load balancing and SSL termination
4. **Docker Compose** - Container orchestration

## Prerequisites

- Docker & Docker Compose (v20.10+)
- Python 3.10+ (for local development)
- Node.js 18+ (for frontend development)
- Git
- At least 4GB RAM and 2GB disk space

## Project Structure

```
genesis_backend/
├── api/
│   └── main.py                 # FastAPI application
├── frontend/
│   ├── src/
│   │   ├── app/               # Next.js app directory
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── services/          # API services
│   │   └── types/             # TypeScript types
│   ├── package.json
│   ├── tsconfig.json
│   └── tailwind.config.js
├── src/                        # Backend Python source
├── data/
│   ├── processed/
│   │   ├── qbel_params.npy
│   │   └── qbel_meta.json
│   └── raw/
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── .env.example
└── README.md
```

## Local Development Setup

### 1. Clone the Repository

```bash
cd genesis_backend
git clone <repository-url> .
```

### 2. Setup Backend

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Train models (if needed)
python scripts/train_ai_layer.py
python scripts/train_qbel.py

# Start API server
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

API will be available at: http://localhost:8000

### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.local.example .env.local
# Edit .env.local and set API_BASE_URL=http://localhost:8000

# Start development server
npm run dev
```

Frontend will be available at: http://localhost:3000

## Docker Deployment

### 1. Build Docker Images

```bash
# Build both images
docker-compose build

# Or build individually
docker build -f Dockerfile.backend -t arthaiq-api:latest .
docker build -f Dockerfile.frontend -t arthaiq-frontend:latest .
```

### 2. Start Services

```bash
# Start all services
docker-compose up

# Start in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api
docker-compose logs -f frontend
```

### 3. Verify Deployment

```bash
# Check health
curl http://localhost/health

# Access frontend
open http://localhost:3000

# Access API documentation
open http://localhost:8000/docs
```

### 4. Stop Services

```bash
# Stop and remove containers
docker-compose down

# Stop but keep volumes
docker-compose stop

# Remove volumes (careful - deletes data)
docker-compose down -v
```

## Environment Configuration

Create a `.env` file in the project root:

```env
# Backend
API_HOST=0.0.0.0
API_PORT=8000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=development
```

For production, update these values accordingly.

## Production Deployment

### 1. AWS EC2 Deployment

```bash
# SSH into your EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Install Docker and Docker Compose
sudo yum update -y
sudo amazon-linux-extras install docker -y
sudo usermod -a -G docker ec2-user

curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone repository
git clone <repository-url>
cd genesis_backend

# Configure environment
cp .env.example .env
nano .env  # Edit with production values

# Start services
docker-compose up -d
```

### 2. Google Cloud Run Deployment

```bash
# Build and push backend image
gcloud builds submit --tag gcr.io/YOUR_PROJECT/arthaiq-api -f Dockerfile.backend

# Build and push frontend image  
gcloud builds submit --tag gcr.io/YOUR_PROJECT/arthaiq-frontend -f Dockerfile.frontend

# Deploy backend
gcloud run deploy arthaiq-api \
  --image gcr.io/YOUR_PROJECT/arthaiq-api \
  --platform managed \
  --region us-central1 \
  --port 8000

# Deploy frontend
gcloud run deploy arthaiq-frontend \
  --image gcr.io/YOUR_PROJECT/arthaiq-frontend \
  --platform managed \
  --region us-central1 \
  --port 3000 \
  --set-env-vars API_BASE_URL=https://arthaiq-api-xxx.run.app
```

### 3. Kubernetes Deployment

Create `k8s-deployment.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: arthaiq-api
spec:
  selector:
    app: arthaiq-api
  ports:
    - port: 8000
      targetPort: 8000
  type: ClusterIP

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: arthaiq-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: arthaiq-api
  template:
    metadata:
      labels:
        app: arthaiq-api
    spec:
      containers:
      - name: api
        image: arthaiq-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: API_HOST
          value: "0.0.0.0"
        - name: API_PORT
          value: "8000"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10

---
apiVersion: v1
kind: Service
metadata:
  name: arthaiq-frontend
spec:
  selector:
    app: arthaiq-frontend
  ports:
    - port: 80
      targetPort: 3000
  type: LoadBalancer

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: arthaiq-frontend
spec:
  replicas: 2
  selector:
    matchLabels:
      app: arthaiq-frontend
  template:
    metadata:
      labels:
        app: arthaiq-frontend
    spec:
      containers:
      - name: frontend
        image: arthaiq-frontend:latest
        ports:
        - containerPort: 3000
        env:
        - name: API_BASE_URL
          value: "http://arthaiq-api:8000"
```

Deploy to Kubernetes:

```bash
kubectl apply -f k8s-deployment.yaml
kubectl get services
```

## SSL/TLS Configuration

### 1. Using Let's Encrypt with Nginx

Update `nginx.conf`:

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # ... rest of configuration
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

### 2. Using AWS Certificate Manager

Set up ALB with ACM certificate and update security groups.

## Monitoring & Logging

### 1. View Logs

```bash
# Docker logs
docker-compose logs -f api
docker-compose logs -f frontend

# Persistent logs
docker-compose logs api > logs/api.log
```

### 2. Health Checks

```bash
# API health
curl http://localhost:8000/health

# Frontend connectivity
curl http://localhost:3000
```

### 3. Metrics (Optional Setup)

Install Prometheus and Grafana:

```bash
docker-compose -f docker-compose.monitoring.yml up
```

## Backup & Recovery

### 1. Backup Data

```bash
# Backup processed data
docker cp arthaiq-api:/app/data/processed ./backups/processed-$(date +%Y%m%d)

# Backup AI models
docker cp arthaiq-api:/app/artha_ai_artifacts.pkl ./backups/ai-model-$(date +%Y%m%d).pkl
```

### 2. Restore Data

```bash
docker cp ./backups/qbel_params.npy arthaiq-api:/app/data/processed/
docker restart arthaiq-api
```

## Troubleshooting

### API Server Won't Start

```bash
# Check logs
docker-compose logs api

# Common issues:
# - Models not trained: Run scripts/train_ai_layer.py and scripts/train_qbel.py
# - Port already in use: Change API_PORT in .env
# - Missing dependencies: Rebuild with docker-compose build --no-cache
```

### Frontend Can't Connect to API

```bash
# Verify API is running
curl http://localhost:8000/health

# Check network connectivity
docker-compose exec frontend curl http://api:8000/health

# Update API_BASE_URL in environment
docker-compose down
# Edit .env
docker-compose up
```

### Performance Issues

```bash
# Monitor resources
docker stats

# Scale services (Docker Swarm/Kubernetes)
docker-compose up --scale api=3

# Check API response time
curl -o /dev/null -s -w '%{time_total}\n' http://localhost:8000/health
```

## Security Checklist

- [ ] Change default environment variables
- [ ] Enable authentication and authorization
- [ ] Use HTTPS/TLS in production
- [ ] Implement rate limiting
- [ ] Set up firewall rules
- [ ] Enable CORS appropriately
- [ ] Use strong database credentials
- [ ] Regular security updates
- [ ] Enable audit logging
- [ ] Restrict API access by IP (if applicable)

## Performance Optimization

### 1. Backend Optimization

```python
# In api/main.py
app = FastAPI(
    # ... other settings
    description="...",
)

# Add caching
from functools import lru_cache

@app.get("/api/v1/config/actions")
@lru_cache(maxsize=1)
async def get_action_config():
    # ...
```

### 2. Frontend Optimization

```javascript
// In frontend/next.config.js
const nextConfig = {
  compress: true,
  swcMinify: true,
  poweredByHeader: false,
  // Enable image optimization
  images: {
    unoptimized: true, // For static export
  }
}
```

### 3. Database Optimization (if added)

- Add indexes on frequently queried fields
- Use connection pooling
- Implement caching layer

## Maintenance Tasks

### Weekly

```bash
# Update Docker images
docker-compose pull
docker-compose up -d

# Check logs for errors
docker-compose logs | grep ERROR
```

### Monthly

```bash
# Clean up unused images
docker image prune -a

# Backup data
./scripts/backup.sh

# Update dependencies
npm outdated
pip list --outdated
```

### Quarterly

```bash
# Security updates
docker-compose build --no-cache
docker-compose up -d

# Performance review
docker stats --no-stream
```

## Support & Issues

For issues or questions:

1. Check API logs: `docker-compose logs api`
2. Check frontend logs: `docker-compose logs frontend`
3. Review this guide's troubleshooting section
4. Check GitHub issues or documentation

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Docker Documentation](https://docs.docker.com/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Project README](../README.md)
