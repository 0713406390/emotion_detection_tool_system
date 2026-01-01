# 🚀 Deployment Guide

This guide covers deploying the Emotion Detection System to various cloud platforms.

## 📋 Pre-Deployment Checklist

- [ ] Set `DEBUG = False` in production configuration
- [ ] Configure environment variables
- [ ] Set up HTTPS (required for camera access in browsers)
- [ ] Configure CORS for your domain
- [ ] Set up logging and monitoring
- [ ] Test locally in production mode
- [ ] Prepare database for emotion storage (optional)

---

## 🐳 Docker Deployment

### Build Docker Image

```bash
docker build -t emotion-detection-system .
```

### Run Container Locally

```bash
docker run -p 5000:5000 emotion-detection-system
```

### Docker Compose

```bash
docker-compose up -d
```

The `docker-compose.yml` file is already configured in your project.

---

## ☁️ Heroku Deployment

### Prerequisites
- Heroku account
- Heroku CLI installed

### Step 1: Create Heroku App

```bash
heroku login
heroku create your-emotion-detection-app
```

### Step 2: Add Buildpacks

```bash
heroku buildpacks:add --index 1 heroku/python
heroku buildpacks:add --index 2 https://github.com/heroku/heroku-buildpack-apt
```

### Step 3: Create Procfile

Already exists in your project:
```
web: gunicorn --bind 0.0.0.0:$PORT src.app:app
```

### Step 4: Add Production Dependencies

Add to `requirements.txt`:
```
gunicorn==20.1.0
```

### Step 5: Set Environment Variables

```bash
heroku config:set FLASK_ENV=production
heroku config:set DETECTION_METHOD=deepface
heroku config:set CAMERA_INDEX=0
```

### Step 6: Deploy

```bash
git add .
git commit -m "Prepare for Heroku deployment"
git push heroku main
```

### Step 7: Open Application

```bash
heroku open
```

### Important Notes for Heroku
- **Camera access**: Heroku doesn't support webcam access. This is for API-only deployments or image upload features.
- **Dynos**: Use at least Standard dyno for better performance
- **SSL**: Heroku provides free SSL certificates

---

## 🔷 Microsoft Azure Deployment

### Method 1: Azure App Service (Recommended)

#### Prerequisites
- Azure account
- Azure CLI installed

#### Step 1: Login to Azure

```bash
az login
```

#### Step 2: Create Resource Group

```bash
az group create --name EmotionDetectionRG --location eastus
```

#### Step 3: Create App Service Plan

```bash
az appservice plan create \
  --name EmotionDetectionPlan \
  --resource-group EmotionDetectionRG \
  --sku B1 \
  --is-linux
```

#### Step 4: Create Web App

```bash
az webapp create \
  --resource-group EmotionDetectionRG \
  --plan EmotionDetectionPlan \
  --name your-emotion-app \
  --runtime "PYTHON:3.9"
```

#### Step 5: Configure Deployment

```bash
az webapp config appsettings set \
  --resource-group EmotionDetectionRG \
  --name your-emotion-app \
  --settings FLASK_ENV=production DETECTION_METHOD=deepface
```

#### Step 6: Deploy Code

```bash
# Using local Git
az webapp deployment source config-local-git \
  --resource-group EmotionDetectionRG \
  --name your-emotion-app

# Get deployment URL and push
git remote add azure <deployment-url>
git push azure main
```

#### Step 7: Enable HTTPS

```bash
az webapp update \
  --resource-group EmotionDetectionRG \
  --name your-emotion-app \
  --https-only true
```

### Method 2: Azure Container Instances

```bash
# Build and push to Azure Container Registry
az acr create --resource-group EmotionDetectionRG --name emotionregistry --sku Basic
az acr build --registry emotionregistry --image emotion-detection:v1 .

# Create container instance
az container create \
  --resource-group EmotionDetectionRG \
  --name emotion-detection-container \
  --image emotionregistry.azurecr.io/emotion-detection:v1 \
  --dns-name-label emotion-detection-app \
  --ports 5000
```

---

## 🟢 Google Cloud Platform Deployment

### Method 1: Cloud Run (Serverless)

#### Prerequisites
- Google Cloud account
- gcloud CLI installed

#### Step 1: Initialize gcloud

```bash
gcloud init
gcloud auth login
```

#### Step 2: Enable Required APIs

```bash
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

#### Step 3: Build Container

```bash
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/emotion-detection
```

#### Step 4: Deploy to Cloud Run

```bash
gcloud run deploy emotion-detection \
  --image gcr.io/YOUR_PROJECT_ID/emotion-detection \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 5000 \
  --memory 2Gi \
  --set-env-vars FLASK_ENV=production,DETECTION_METHOD=deepface
```

#### Step 5: Get Service URL

```bash
gcloud run services describe emotion-detection --region us-central1 --format='value(status.url)'
```

### Method 2: App Engine

Create `app.yaml`:
```yaml
runtime: python39
entrypoint: gunicorn -b :$PORT src.app:app

instance_class: F2

automatic_scaling:
  target_cpu_utilization: 0.65
  min_instances: 1
  max_instances: 10

env_variables:
  FLASK_ENV: "production"
  DETECTION_METHOD: "deepface"
```

Deploy:
```bash
gcloud app deploy
```

---

## 🟠 AWS Deployment

### Method 1: Elastic Beanstalk

#### Step 1: Install EB CLI

```bash
pip install awsebcli
```

#### Step 2: Initialize EB Application

```bash
eb init -p python-3.9 emotion-detection-app --region us-east-1
```

#### Step 3: Create Environment

```bash
eb create emotion-detection-env
```

#### Step 4: Configure Environment

```bash
eb setenv FLASK_ENV=production DETECTION_METHOD=deepface
```

#### Step 5: Deploy

```bash
eb deploy
```

#### Step 6: Open Application

```bash
eb open
```

### Method 2: EC2 Instance

#### Step 1: Launch EC2 Instance
- Ubuntu 20.04 LTS
- t2.medium or larger
- Open ports: 22 (SSH), 80 (HTTP), 443 (HTTPS)

#### Step 2: Connect and Setup

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3-pip python3-venv nginx -y

# Clone repository
git clone https://github.com/yourusername/emotion_detection_tool_system.git
cd emotion_detection_tool_system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

#### Step 3: Configure Nginx

Create `/etc/nginx/sites-available/emotion-detection`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/emotion-detection /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Step 4: Create Systemd Service

Create `/etc/systemd/system/emotion-detection.service`:
```ini
[Unit]
Description=Emotion Detection System
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/emotion_detection_tool_system
Environment="PATH=/home/ubuntu/emotion_detection_tool_system/venv/bin"
ExecStart=/home/ubuntu/emotion_detection_tool_system/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:5000 src.app:app

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable emotion-detection
sudo systemctl start emotion-detection
sudo systemctl status emotion-detection
```

#### Step 5: Setup SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

---

## 🔒 Production Configuration

### Create `production_config.py`

```python
import os

class ProductionConfig:
    DEBUG = False
    TESTING = False
    
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    
    # Database (if using)
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Detection settings
    DETECTION_METHOD = os.environ.get('DETECTION_METHOD', 'deepface')
    CONFIDENCE_THRESHOLD = float(os.environ.get('CONFIDENCE_THRESHOLD', '0.5'))
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
```

### Update `src/app.py` for Production

Add at the top:
```python
import os
from production_config import ProductionConfig

if os.environ.get('FLASK_ENV') == 'production':
    app.config.from_object(ProductionConfig)
```

---

## 📊 Monitoring & Logging

### Application Insights (Azure)

```python
from opencensus.ext.azure.log_exporter import AzureLogHandler
import logging

logger = logging.getLogger(__name__)
logger.addHandler(AzureLogHandler(
    connection_string='InstrumentationKey=your-key-here'
))
```

### Google Cloud Logging

```python
import google.cloud.logging
client = google.cloud.logging.Client()
client.setup_logging()
```

### AWS CloudWatch

```bash
# Install CloudWatch agent
sudo yum install amazon-cloudwatch-agent

# Configure logs
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
    -a fetch-config \
    -m ec2 \
    -c file:/opt/aws/amazon-cloudwatch-agent/etc/config.json \
    -s
```

---

## 🔧 Environment Variables

Required environment variables for production:

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (production/development) | development |
| `SECRET_KEY` | Flask secret key | random |
| `DETECTION_METHOD` | Emotion detection backend | deepface |
| `CONFIDENCE_THRESHOLD` | Minimum confidence score | 0.5 |
| `CAMERA_INDEX` | Camera device index | 0 |
| `PORT` | Server port | 5000 |
| `CORS_ORIGINS` | Allowed CORS origins | * |
| `LOG_LEVEL` | Logging level | INFO |

---

## ⚡ Performance Optimization

### 1. Use Production WSGI Server

Replace Flask development server with Gunicorn:
```bash
gunicorn --workers 4 --threads 2 --bind 0.0.0.0:5000 src.app:app
```

### 2. Enable Caching

Install Redis:
```python
from flask_caching import Cache

cache = Cache(app, config={
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': os.environ.get('REDIS_URL')
})
```

### 3. Optimize Model Loading

Load models once at startup, not per request.

### 4. Use CDN for Static Assets

Serve CSS/JS from CDN in production.

---

## 🛡️ Security Best Practices

1. **Never commit secrets** - Use environment variables
2. **Enable HTTPS only** - Required for camera access
3. **Set CORS properly** - Don't use `*` in production
4. **Rate limiting** - Prevent API abuse
5. **Input validation** - Sanitize all inputs
6. **Regular updates** - Keep dependencies updated
7. **Monitoring** - Set up alerts for errors

---

## 🧪 Testing Deployment

### Local Production Test

```bash
# Set production environment
export FLASK_ENV=production

# Run with Gunicorn
gunicorn --bind 0.0.0.0:5000 src.app:app

# Test API
curl http://localhost:5000/health
```

### Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 http://your-domain.com/api/emotions/current

# Using wrk
wrk -t12 -c400 -d30s http://your-domain.com/
```

---

## 📞 Support

For deployment issues:
- Check logs: `heroku logs --tail` or equivalent
- Review [GitHub Issues](https://github.com/yourusername/emotion_detection_tool_system/issues)
- Consult platform-specific documentation

---

**Remember**: Camera access requires HTTPS in production browsers!
