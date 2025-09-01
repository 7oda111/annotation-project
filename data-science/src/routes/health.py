from fastapi import APIRouter
from datetime import datetime
import psutil
import os

health = APIRouter(
    prefix="/health",
    tags=["Health Check"]
)

@health.get("/")
async def health_check():
    """
    Basic health check endpoint
    
    Returns:
        System health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "ai-annotation-platform",
        "version": "1.0.0"
    }

@health.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check with system metrics
    
    Returns:
        Detailed system health information
    """
    # Get system metrics
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('.')
    
    # Check model files
    models_dir = os.path.join("static", "models")
    model_files = []
    if os.path.exists(models_dir):
        model_files = [f for f in os.listdir(models_dir) if f.endswith('.pt')]
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "ai-annotation-platform",
        "version": "1.0.0",
        "system": {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "used": memory.used,
                "percent": memory.percent
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            }
        },
        "models": {
            "count": len(model_files),
            "files": model_files
        }
    }