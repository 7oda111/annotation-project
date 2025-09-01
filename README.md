# 🤖 AI Annotation Platform

A powerful, production-ready AI-powered image and video annotation platform built with FastAPI, YOLO, and SAM (Segment Anything Model).

## ✨ Features

### 🖼️ Image Annotation
- **YOLO Integration**: Detect known objects (cars, people, etc.)
- **SAM Integration**: Segment any objects in images
- **Hybrid Processing**: Combines YOLO + SAM for comprehensive annotation
- **Real-time Processing**: Fast image annotation via REST API

### 🎬 Video Annotation
- **Frame Extraction**: Smart sampling from video files
- **Batch Processing**: Efficient multi-frame processing
- **Visual Output**: Generate annotated frames with bounding boxes
- **Progress Tracking**: Real-time processing status updates
- **Large Video Support**: Handle videos up to 8+ minutes

### 🏷️ Label Management
- **Dynamic Labeling**: Add, correct, and categorize objects
- **Statistics**: Track annotation counts and success rates
- **Dataset Association**: Link labels to datasets
- **Export Ready**: Structured data for ML pipelines

### 🎨 Visual Annotations
- **Bounding Boxes**: Green boxes for known objects
- **Segmentation**: Orange polygons for unknown objects
- **Labels**: Confidence scores and object names
- **High Quality**: 95% JPEG quality output

## 🚀 Quick Start

### Option 1: Docker Deployment (Recommended)
```bash
# Clone repository
git clone <repo-url>
cd any-project-template

# Deploy with one command
./deploy.sh
```

### Option 2: Manual Setup
```bash
# Install dependencies
cd data-science
pip install -r requirements.txt

# Set up environment
cp ../.env.production .env

# Run development server
python src/main.py
```

**Access your platform**: http://localhost:8000/docs

## 📚 API Documentation

### Image Annotation
```bash
# Annotate single image
curl -X POST "http://localhost:8000/annotation-api/data-science/v1/annotation/annotate" \
  -F "file=@image.jpg"
```

### Video Annotation
```bash
# Process video
curl -X POST "http://localhost:8000/annotation-api/data-science/v1/annotation/annotate_video?sample_rate=5" \
  -F "file=@video.mp4"

# Check status
curl "http://localhost:8000/annotation-api/data-science/v1/annotation/video_status/{video_id}"

# Get results
curl "http://localhost:8000/annotation-api/data-science/v1/annotation/video_results/{video_id}"

# Download annotated frame
curl "http://localhost:8000/annotation-api/data-science/v1/annotation/video_frame_image/{video_id}/0?frame_type=annotated"
```

### Label Management
```bash
# Add label
curl -X POST "http://localhost:8000/annotation-api/data-science/v1/annotation/add_label?obj_id=car1&label=sedan"

# Get statistics
curl "http://localhost:8000/annotation-api/data-science/v1/annotation/stats"
```

## 🏗️ Architecture

```
📂 Project Structure
├── 🚀 FastAPI Backend (Python)
│   ├── 🤖 AI Services (YOLO + SAM)
│   ├── 🎬 Video Processing Pipeline
│   ├── 🏷️ Label Management System
│   └── 📊 REST API Endpoints
├── 🐳 Docker Configuration
└── 📖 Documentation
```

### Technology Stack
- **Backend**: FastAPI (Python 3.11)
- **AI Models**: YOLOv11, SAM 2.1
- **Image Processing**: OpenCV, PIL
- **Deployment**: Docker, Docker Compose
- **Documentation**: OpenAPI/Swagger

## 🎯 Use Cases

### 🚗 Autonomous Vehicles
- Road scene annotation
- Object detection and tracking
- Dataset preparation for training

### 🏭 Industrial Inspection
- Defect detection in manufacturing
- Quality control automation
- Equipment monitoring

### 📱 Content Moderation
- Social media content analysis
- Automated content flagging
- User-generated content review

### 🏥 Medical Imaging
- Medical scan annotation
- Pathology detection
- Research data preparation

## 🔧 Configuration

### Environment Variables
```env
APP_NAME=ai-annotation-platform
DOMAIN=0.0.0.0
DATA_SCIENCE_PORT=8000
DEBUG_MODE=false
```

### Processing Parameters
- **sample_rate**: Frame extraction frequency (1-60)
- **batch_size**: Concurrent processing (5-20)
- **model_size**: AI model size (nano, small, medium, large)

## 📊 Performance

### Benchmarks
- **Image Processing**: ~1-3 seconds per image
- **Video Processing**: ~30 seconds per minute of video
- **Concurrent Users**: 10+ simultaneous requests
- **File Support**: Up to 100MB uploads

### Optimization Tips
- Use GPU acceleration for faster processing
- Adjust `sample_rate` for large videos
- Monitor memory usage during batch processing

## 🛠️ Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run with hot reload
python src/main.py

# Run tests
python -m pytest tests/
```

### Adding New Models
1. Place model files in `src/static/models/`
2. Update `AutoAnnotate` class in `services/main.py`
3. Add model configuration options

## 📈 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed server deployment instructions.

### Production Checklist
- [ ] Configure SSL certificates
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy
- [ ] Implement rate limiting
- [ ] Set up health checks

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **YOLO**: Ultralytics YOLOv11
- **SAM**: Meta's Segment Anything Model
- **FastAPI**: Modern Python web framework
- **OpenCV**: Computer vision library

---

**🚀 Ready to deploy your AI Annotation Platform!**

For questions or support, check the documentation at `/docs` endpoint or review the deployment guide.