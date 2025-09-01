# AI Annotation Platform - Server Deployment Guide

## 🎯 Overview
This guide covers deploying the AI-powered image and video annotation platform to your production server.

## 📋 Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+ recommended) or Windows Server
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 50GB minimum (more for video processing)
- **CPU**: 4+ cores recommended
- **GPU**: Optional but recommended for faster processing

### Software Dependencies
- Docker 20.10+
- Docker Compose 2.0+
- Git (for cloning repository)

## 🚀 Quick Deployment

### 1. Clone Repository
```bash
git clone <your-repo-url>
cd any-project-template
```

### 2. Run Deployment Script
```bash
./deploy.sh
```

### 3. Access Application
- **API Documentation**: http://your-server:8000/docs
- **Health Check**: http://your-server:8000/

## 📦 Manual Deployment

### 1. Environment Setup
```bash
# Copy production environment
cp .env.production .env

# Edit configuration as needed
nano .env
```

### 2. Docker Deployment
```bash
# Build and start services
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

### 3. Production with Nginx
```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d
```

## 🔧 Configuration

### Environment Variables
```env
APP_NAME=ai-annotation-platform
APP_DESCRIPTION=AI-powered annotation platform
DOMAIN=0.0.0.0
DEBUG_MODE=false
DATA_SCIENCE_PORT=8000
DATA_SCIENCE_VERSION=1.0.0
```

### Model Files (Required)
Place AI model files in `data-science/src/static/models/`:
- `yolo11l-seg.pt`
- `yolo11m-seg.pt`
- `sam2.1_b.pt`
- `sam2.1_l.pt`

**Note**: Model files are large (~100-500MB each). Download from official sources.

## 🌐 API Endpoints

### Core Features
- **Image Annotation**: `POST /annotation-api/data-science/v1/annotation/annotate`
- **Video Annotation**: `POST /annotation-api/data-science/v1/annotation/annotate_video`
- **Processing Status**: `GET /annotation-api/data-science/v1/annotation/video_status/{id}`
- **Results**: `GET /annotation-api/data-science/v1/annotation/video_results/{id}`

### Label Management
- Add Label: `POST /annotation-api/data-science/v1/annotation/add_label`
- Get Stats: `GET /annotation-api/data-science/v1/annotation/stats`
- List Videos: `GET /annotation-api/data-science/v1/annotation/video_list`

### File Access
- Frame Images: `GET /annotation-api/data-science/v1/annotation/video_frame_image/{id}/{frame}`
- Cleanup: `DELETE /annotation-api/data-science/v1/annotation/video_cleanup/{id}`

## 🔒 Security Considerations

### Production Hardening
1. **Firewall**: Limit access to port 8000
2. **HTTPS**: Use SSL certificates in production
3. **Rate Limiting**: Configure nginx rate limits
4. **File Uploads**: Monitor disk usage for video uploads

### Recommended nginx SSL Configuration
```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    
    # SSL hardening
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
}
```

## 📊 Monitoring & Maintenance

### Health Checks
```bash
# Application health
curl http://localhost:8000/

# Docker status
docker-compose ps
docker-compose logs --tail=50
```

### Performance Monitoring
- **CPU/Memory**: Monitor during video processing
- **Disk Space**: Video files can consume significant space
- **Processing Time**: Large videos (>5min) may take 30+ minutes

### Maintenance Tasks
```bash
# Update application
git pull
docker-compose build --no-cache
docker-compose up -d

# Clean old videos
curl -X DELETE "http://localhost:8000/annotation-api/data-science/v1/annotation/video_cleanup/{video_id}"

# View logs
docker-compose logs -f ai-annotation-platform
```

## 🛠 Troubleshooting

### Common Issues

#### 1. Out of Memory
```bash
# Check memory usage
docker stats

# Increase Docker memory limits
# Edit docker-compose.yml:
services:
  ai-annotation-platform:
    deploy:
      resources:
        limits:
          memory: 8G
```

#### 2. Model Files Missing
```bash
# Check model directory
ls -la data-science/src/static/models/

# Download missing models from official sources
```

#### 3. Video Processing Stuck
```bash
# Check processing status
curl "http://localhost:8000/annotation-api/data-science/v1/annotation/video_status/{video_id}"

# Force cleanup if needed
curl -X DELETE "http://localhost:8000/annotation-api/data-science/v1/annotation/video_cleanup/{video_id}?force=true"
```

#### 4. High CPU Usage
- Reduce `batch_size` in video processing
- Use higher `sample_rate` for large videos
- Consider GPU acceleration

## 📈 Scaling

### Horizontal Scaling
- Use load balancer (nginx upstream)
- Deploy multiple instances
- Shared storage for video files

### Performance Optimization
- GPU acceleration for AI models
- Redis for caching
- Database for persistent storage
- CDN for static files

## 🔄 Updates & Backup

### Application Updates
```bash
git pull
docker-compose build --no-cache
docker-compose up -d
```

### Data Backup
```bash
# Backup video data
tar -czf videos-backup-$(date +%Y%m%d).tar.gz data-science/src/static/videos/

# Backup configuration
cp .env .env.backup
```

## 📞 Support

- **Documentation**: Check `/docs` endpoint
- **Logs**: `docker-compose logs -f`
- **Issues**: Monitor application logs for errors
- **Performance**: Use `docker stats` for resource monitoring

---

**🎉 Your AI Annotation Platform is ready for production!**