# 🚀 Deployment Guide

Complete guide for deploying Car Damage Assessment AI to various platforms.

## Table of Contents

1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Platforms](#cloud-platforms)
4. [Production Considerations](#production-considerations)

---

## Local Development

### Quick Start

```bash
# Clone repository
git clone <repository-url>
cd Car-Damage-Assessment-AI

# Run quick start script
./run.sh
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Run tests
python test_detector.py

# Start application
streamlit run app.py
```

Access at: `http://localhost:8501`

---

## Docker Deployment

### Single Container

```bash
# Build image
docker build -t car-damage-ai:latest .

# Run container
docker run -d \
  --name car-damage-ai \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/models:/app/models \
  car-damage-ai:latest

# View logs
docker logs -f car-damage-ai

# Stop container
docker stop car-damage-ai
```

### Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

Access at: `http://localhost:8501`

---

## Cloud Platforms

### AWS (Elastic Beanstalk)

1. **Install EB CLI**
```bash
pip install awsebcli
```

2. **Initialize EB Application**
```bash
eb init -p docker car-damage-ai
```

3. **Create Environment**
```bash
eb create car-damage-ai-env
```

4. **Deploy**
```bash
eb deploy
```

5. **Open Application**
```bash
eb open
```

### Google Cloud Platform (Cloud Run)

1. **Build and Push Image**
```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build image
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/car-damage-ai

# Deploy to Cloud Run
gcloud run deploy car-damage-ai \
  --image gcr.io/YOUR_PROJECT_ID/car-damage-ai \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2
```

### Azure (Container Instances)

1. **Create Resource Group**
```bash
az group create --name car-damage-ai-rg --location eastus
```

2. **Create Container Registry**
```bash
az acr create --resource-group car-damage-ai-rg \
  --name cardamageai --sku Basic
```

3. **Build and Push Image**
```bash
az acr build --registry cardamageai \
  --image car-damage-ai:latest .
```

4. **Deploy Container**
```bash
az container create \
  --resource-group car-damage-ai-rg \
  --name car-damage-ai \
  --image cardamageai.azurecr.io/car-damage-ai:latest \
  --dns-name-label car-damage-ai \
  --ports 8501
```

### Heroku

1. **Create Heroku App**
```bash
heroku create car-damage-ai
```

2. **Add Container Registry**
```bash
heroku container:login
```

3. **Build and Push**
```bash
heroku container:push web -a car-damage-ai
```

4. **Release**
```bash
heroku container:release web -a car-damage-ai
```

5. **Open App**
```bash
heroku open -a car-damage-ai
```

### Streamlit Cloud

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
- Go to [share.streamlit.io](https://share.streamlit.io)
- Connect GitHub repository
- Select `app.py` as main file
- Click "Deploy"

---

## Production Considerations

### Performance Optimization

1. **Enable GPU Support** (if available)
```dockerfile
# In Dockerfile, use CUDA base image
FROM nvidia/cuda:11.8.0-cudnn8-runtime-ubuntu22.04
```

2. **Configure Resource Limits**
```yaml
# In docker-compose.yml
services:
  car-damage-ai:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

3. **Enable Caching**
```python
# In app.py, use Streamlit caching
@st.cache_resource
def load_model():
    return CarDamageDetector()
```

### Security

1. **Environment Variables**
```bash
# Never commit .env file
# Use secrets management in production
export CONFIDENCE_THRESHOLD=0.5
export ENABLE_AUDIT_LOGGING=true
```

2. **HTTPS Configuration**
```bash
# Use reverse proxy (nginx)
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

3. **Authentication**
```python
# Add authentication to Streamlit app
import streamlit_authenticator as stauth

authenticator = stauth.Authenticate(
    credentials,
    'cookie_name',
    'signature_key',
    cookie_expiry_days=30
)

name, authentication_status, username = authenticator.login('Login', 'main')

if authentication_status:
    # Show app
    pass
elif authentication_status == False:
    st.error('Username/password is incorrect')
```

### Monitoring

1. **Application Logs**
```bash
# Configure logging
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

2. **Health Checks**
```python
# Add health check endpoint
@app.route('/health')
def health():
    return {'status': 'healthy', 'timestamp': datetime.now().isoformat()}
```

3. **Metrics Collection**
```python
# Track usage metrics
from prometheus_client import Counter, Histogram

request_count = Counter('requests_total', 'Total requests')
processing_time = Histogram('processing_seconds', 'Processing time')
```

### Scaling

1. **Horizontal Scaling**
```bash
# Kubernetes deployment
kubectl scale deployment car-damage-ai --replicas=3
```

2. **Load Balancing**
```yaml
# docker-compose with load balancer
services:
  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
  
  app1:
    build: .
    expose:
      - "8501"
  
  app2:
    build: .
    expose:
      - "8501"
```

3. **Database for Audit Logs**
```python
# Use PostgreSQL for audit logs
import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="car_damage_ai",
    user="admin",
    password="password"
)
```

### Backup and Recovery

1. **Data Backup**
```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
tar -czf backup_$DATE.tar.gz data/ outputs/ models/ policies/
```

2. **Database Backup**
```bash
# PostgreSQL backup
pg_dump -U admin car_damage_ai > backup_$DATE.sql
```

3. **Disaster Recovery**
```bash
# Restore from backup
tar -xzf backup_20260127_120000.tar.gz
psql -U admin car_damage_ai < backup_20260127_120000.sql
```

### CI/CD Pipeline

**GitHub Actions Example:**

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python test_detector.py
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to production
        run: |
          # Your deployment commands here
          echo "Deploying to production..."
```

---

## Environment-Specific Configuration

### Development
```bash
DEBUG_MODE=true
ENABLE_AUDIT_LOGGING=false
LOG_LEVEL=DEBUG
```

### Staging
```bash
DEBUG_MODE=false
ENABLE_AUDIT_LOGGING=true
LOG_LEVEL=INFO
```

### Production
```bash
DEBUG_MODE=false
ENABLE_AUDIT_LOGGING=true
LOG_LEVEL=WARNING
ENABLE_HTTPS=true
REQUIRE_AUTHENTICATION=true
```

---

## Troubleshooting

### Common Issues

1. **Port Already in Use**
```bash
# Find process using port 8501
lsof -i :8501
# Kill process
kill -9 <PID>
```

2. **Memory Issues**
```bash
# Increase Docker memory limit
docker run -m 4g car-damage-ai:latest
```

3. **Model Loading Errors**
```bash
# Check model file exists
ls -lh models/
# Verify model path in .env
cat .env | grep MODEL_PATH
```

---

## Support

For deployment issues:
- Check logs: `docker logs car-damage-ai`
- Review documentation: [README.md](README.md)
- Open issue on GitHub

---

*Last Updated: January 27, 2026*
