from .app_settings import AppSettings
from .constants import (
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_VIDEO_FORMATS,
    MAX_IMAGE_SIZE,
    MAX_VIDEO_SIZE,
    DEFAULT_SAMPLE_RATE,
    DEFAULT_BATCH_SIZE,
    MODEL_SIZES,
    MESSAGES
)
from .logging import setup_logging

app_settings = AppSettings()
