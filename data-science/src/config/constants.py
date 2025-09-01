# Application Constants

# Supported file formats
SUPPORTED_IMAGE_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
SUPPORTED_VIDEO_FORMATS = ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv']

# Processing limits
MAX_IMAGE_SIZE = 50 * 1024 * 1024  # 50MB
MAX_VIDEO_SIZE = 500 * 1024 * 1024  # 500MB
MAX_VIDEO_DURATION = 3600  # 1 hour in seconds

# Processing defaults
DEFAULT_SAMPLE_RATE = 5
DEFAULT_BATCH_SIZE = 10
MIN_SAMPLE_RATE = 1
MAX_SAMPLE_RATE = 60
MIN_BATCH_SIZE = 1  
MAX_BATCH_SIZE = 50

# Model configurations
MODEL_SIZES = {
    'nano': {'yolo': 'n', 'sam': 't'},
    'small': {'yolo': 's', 'sam': 's'}, 
    'medium': {'yolo': 'm', 'sam': 'b'},
    'large': {'yolo': 'l', 'sam': 'l'}
}

# Storage paths
MODELS_DIR = "static/models"
VIDEOS_DIR = "static/videos"
TEMP_DIR = "static/runs"

# API response messages
MESSAGES = {
    'video_upload_success': "Video processing started",
    'video_not_found': "Video ID not found",
    'video_processing': "Video is currently being processed",
    'video_completed': "Video processing completed",
    'video_failed': "Video processing failed",
    'invalid_file_type': "Unsupported file type",
    'file_too_large': "File size exceeds limit",
    'processing_error': "Error occurred during processing"
}