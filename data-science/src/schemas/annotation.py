from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x1: float = Field(..., description="Left coordinate")
    y1: float = Field(..., description="Top coordinate") 
    x2: float = Field(..., description="Right coordinate")
    y2: float = Field(..., description="Bottom coordinate")


class ObjectAnnotation(BaseModel):
    name: str = Field(..., description="Object class name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence")
    box: List[float] = Field(..., min_items=4, max_items=4, description="Bounding box coordinates")


class SegmentAnnotation(BaseModel):
    name: str = Field(..., description="Segment name")
    class_id: int = Field(..., description="Class ID (-1 for unknown)")
    segments: Dict[str, List[float]] = Field(..., description="Polygon coordinates")


class FrameAnnotation(BaseModel):
    frame_number: int = Field(..., description="Frame number in video")
    timestamp: float = Field(..., description="Timestamp in seconds")
    yolo_objects: List[ObjectAnnotation] = Field(default=[], description="YOLO detected objects")
    sam_objects: List[SegmentAnnotation] = Field(default=[], description="SAM segmented objects")
    objects_detected: int = Field(..., description="Total objects detected")


class VideoAnnotationRequest(BaseModel):
    sample_rate: int = Field(5, ge=1, le=60, description="Extract every Nth frame")
    batch_size: int = Field(10, ge=1, le=50, description="Frames per processing batch")


class VideoStatus(BaseModel):
    video_id: str = Field(..., description="Unique video identifier")
    status: str = Field(..., description="Processing status")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    total_frames: int = Field(0, description="Total frames to process")
    processed_frames: int = Field(0, description="Frames processed so far")
    created_at: str = Field(..., description="Processing start time")


class VideoResults(BaseModel):
    video_id: str = Field(..., description="Unique video identifier")
    total_frames: int = Field(..., description="Total frames processed")
    processed_frames: int = Field(..., description="Successfully processed frames")
    sample_rate: int = Field(..., description="Frame sampling rate used")
    frames: List[FrameAnnotation] = Field(..., description="Per-frame annotations")
    summary: Dict[str, Any] = Field(..., description="Processing summary statistics")
    completed_at: str = Field(..., description="Processing completion time")


class LabelRequest(BaseModel):
    obj_id: str = Field(..., description="Object identifier")
    label: str = Field(..., description="Object label")


class CategoryRequest(BaseModel):
    obj_id: str = Field(..., description="Object identifier") 
    category: str = Field(..., description="Object category")


class LabelStats(BaseModel):
    total_labeled_objects: int = Field(..., description="Total objects labeled")
    total_categories: int = Field(..., description="Total unique categories")
    total_unique_labels: int = Field(..., description="Total unique labels")
    total_datasets: int = Field(..., description="Total dataset associations")