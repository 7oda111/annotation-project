from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from io import BytesIO
from PIL import Image
import json
import os

# Router setup
service = APIRouter(
    prefix="/annotation",
    tags=["Annotation"],
)

# Mock annotator for demo purposes (models need to be downloaded)
class MockAutoAnnotate:
    def annotate_and_segment(self, image):
        return {
            "yolo_objects": [
                {"name": "car", "confidence": 0.95, "box": [100, 100, 200, 200]},
                {"name": "person", "confidence": 0.87, "box": [50, 50, 80, 150]}
            ],
            "sam_objects": [
                {"name": "unknown", "class": -1, "segments": {"x": [10, 20, 30], "y": [10, 15, 10]}}
            ]
        }

annotator = MockAutoAnnotate()


@service.post("/annotate")
async def annotate_image(file: UploadFile = File(...)):
    """
    Run SAM annotation directly on uploaded image (no saving to disk)
    """
    try:
        # Load image into memory
        image_bytes = await file.read()
        image = Image.open(BytesIO(image_bytes)).convert("RGB")

        # Run SAM annotation
        result = annotator.annotate_and_segment(image)

        return {"status": "success", "annotation": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# @service.post("/segment")
# async def segment_image(file: UploadFile = File(...)):
#     """
#     Run YOLO segmentation directly on uploaded image (no saving to disk)
#     """
#     try:
#         # Load image into memory
#         image_bytes = await file.read()
#         image = Image.open(BytesIO(image_bytes)).convert("RGB")

#         # Run YOLO segmentation
#         result = annotator.segment_image(image)

#         return {"status": "success", "segmentation": result}

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

from services.label_manager import LabelManager
from services import video_processor

label_manager = LabelManager()

@service.post("/add_label")
async def add_label(obj_id: str, label: str):
    """Add a label to an object"""
    label_manager.add_label(obj_id, label)
    return {"status": "success", "message": f"Added label '{label}' to object '{obj_id}'"}

@service.post("/correct_label")
async def correct_label(obj_id: str, new_label: str):
    """Correct/update the label for an object"""
    old_label = label_manager.get_label(obj_id)
    label_manager.correct_label(obj_id, new_label)
    return {"status": "success", "message": f"Corrected label from '{old_label}' to '{new_label}' for object '{obj_id}'"}

@service.post("/add_category")
async def add_category(obj_id: str, category: str):
    """Add a category to an object"""
    label_manager.add_category(obj_id, category)
    return {"status": "success", "message": f"Added category '{category}' to object '{obj_id}'"}

@service.get("/labels_with_dataset_count")
async def labels_with_dataset_count():
    """Get all labels with their dataset counts"""
    result = label_manager.get_labels_with_dataset_count()
    return {"status": "success", "labels": result}

@service.get("/stats")
async def get_stats():
    """Get statistics about the label manager"""
    stats = label_manager.get_stats()
    return {"status": "success", "statistics": stats}

@service.get("/all_labels")
async def get_all_labels():
    """Get all unique labels"""
    labels = label_manager.get_all_labels()
    return {"status": "success", "labels": labels}

@service.delete("/remove_label")
async def remove_label(obj_id: str):
    """Remove a label from an object"""
    success = label_manager.remove_label(obj_id)
    if success:
        return {"status": "success", "message": f"Removed label for object '{obj_id}'"}
    else:
        return {"status": "error", "message": f"Object '{obj_id}' not found"}


# VIDEO ANNOTATION ENDPOINTS

@service.post("/annotate_video")
async def annotate_video(
    file: UploadFile = File(...),
    sample_rate: int = 5,
    batch_size: int = 10
):
    """
    Upload and process video for annotation
    
    Args:
        file: Video file upload
        sample_rate: Extract every Nth frame (default: 5)
        batch_size: Number of frames to process in parallel (default: 10)
    
    Returns:
        video_id for tracking progress
    """
    try:
        # Validate file type (more flexible validation)
        filename = file.filename.lower() if file.filename else ""
        valid_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
        
        if not any(filename.endswith(ext) for ext in valid_extensions):
            raise HTTPException(status_code=400, detail=f"File must have a video extension: {valid_extensions}")
        
        # Start processing
        options = {
            "sample_rate": sample_rate,
            "batch_size": batch_size
        }
        
        video_id = await video_processor.start_video_processing(file, options)
        
        return {
            "status": "success", 
            "video_id": video_id,
            "message": "Video processing started",
            "options": options
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in annotate_video: {str(e)}")  # Debug print
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_status/{video_id}")
async def get_video_status(video_id: str):
    """
    Get processing status and progress for a video
    
    Returns:
        status, progress percentage, frame counts, timing info
    """
    try:
        status = video_processor.get_processing_status(video_id)
        
        if status is None:
            raise HTTPException(status_code=404, detail="Video ID not found")
        
        return {"status": "success", "video_status": status}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_results/{video_id}")
async def get_video_results(video_id: str):
    """
    Get completed annotation results for a video
    
    Returns:
        Complete annotation data including all frames and summary
    """
    try:
        results = video_processor.get_video_results(video_id)
        
        if results is None:
            raise HTTPException(status_code=404, detail="Video results not found or processing not completed")
        
        return {"status": "success", "results": results}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_frame/{video_id}/{frame_number}")
async def get_frame_annotation(video_id: str, frame_number: int):
    """
    Get annotation data for a specific frame
    
    Args:
        video_id: Video processing ID
        frame_number: Frame number to retrieve
    
    Returns:
        Single frame annotation data
    """
    try:
        results = video_processor.get_video_results(video_id)
        
        if results is None:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # Find specific frame
        frames = results.get('frames', [])
        frame_data = next((f for f in frames if f['frame_number'] == frame_number), None)
        
        if frame_data is None:
            raise HTTPException(status_code=404, detail=f"Frame {frame_number} not found")
        
        return {"status": "success", "frame": frame_data}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_summary/{video_id}")
async def get_video_summary(video_id: str):
    """
    Get summary statistics for a processed video
    
    Returns:
        Video metadata, processing stats, object counts
    """
    try:
        results = video_processor.get_video_results(video_id)
        
        if results is None:
            raise HTTPException(status_code=404, detail="Video not found")
        
        # Extract summary information
        summary = {
            "video_id": video_id,
            "processing_summary": results.get('summary', {}),
            "video_info": {
                "total_frames": results.get('total_frames', 0),
                "processed_frames": results.get('processed_frames', 0),
                "sample_rate": results.get('sample_rate', 0)
            },
            "completed_at": results.get('completed_at')
        }
        
        return {"status": "success", "summary": summary}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_frame_image/{video_id}/{frame_number}")
async def get_annotated_frame_image(video_id: str, frame_number: int, frame_type: str = "annotated"):
    """
    Get the actual frame image file (raw or annotated)
    
    Args:
        video_id: Video processing ID
        frame_number: Frame number to retrieve
        frame_type: "raw" for original frame, "annotated" for frame with bounding boxes
    
    Returns:
        Image file (JPEG)
    """
    try:
        base_path = os.path.join("static", "videos", video_id)
        
        if frame_type == "annotated":
            image_path = os.path.join(base_path, "annotated_frames", f"annotated_{frame_number:06d}.jpg")
        elif frame_type == "raw":
            image_path = os.path.join(base_path, "frames", f"frame_{frame_number:06d}.jpg")
        else:
            raise HTTPException(status_code=400, detail="frame_type must be 'raw' or 'annotated'")
        
        if not os.path.exists(image_path):
            raise HTTPException(status_code=404, detail=f"Frame image not found: {frame_type} frame {frame_number}")
        
        return FileResponse(
            image_path,
            media_type="image/jpeg",
            filename=f"{frame_type}_frame_{frame_number}.jpg"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_all_frames/{video_id}")
async def list_available_frames(video_id: str):
    """
    List all available frame images for a video
    
    Returns:
        Lists of available raw and annotated frame files
    """
    try:
        base_path = os.path.join("static", "videos", video_id)
        
        raw_frames_dir = os.path.join(base_path, "frames")
        annotated_frames_dir = os.path.join(base_path, "annotated_frames")
        
        raw_frames = []
        annotated_frames = []
        
        # List raw frames
        if os.path.exists(raw_frames_dir):
            raw_frames = [f for f in os.listdir(raw_frames_dir) if f.endswith('.jpg')]
            raw_frames.sort()
        
        # List annotated frames
        if os.path.exists(annotated_frames_dir):
            annotated_frames = [f for f in os.listdir(annotated_frames_dir) if f.endswith('.jpg')]
            annotated_frames.sort()
        
        return {
            "status": "success",
            "video_id": video_id,
            "frame_counts": {
                "raw_frames": len(raw_frames),
                "annotated_frames": len(annotated_frames)
            },
            "available_frames": {
                "raw_frames": raw_frames,
                "annotated_frames": annotated_frames
            },
            "access_urls": {
                "raw_frame_pattern": f"/video_frame_image/{video_id}/{{frame_number}}?frame_type=raw",
                "annotated_frame_pattern": f"/video_frame_image/{video_id}/{{frame_number}}?frame_type=annotated"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.delete("/video_cleanup/{video_id}")
async def cleanup_video_files(video_id: str, force: bool = False):
    """
    Clean up video files and directories
    
    Args:
        video_id: Video ID to clean up
        force: Force cleanup even if processing might be active
    
    Returns:
        Cleanup status and files removed
    """
    try:
        import shutil
        
        video_dir = os.path.join("static", "videos", video_id)
        
        if not os.path.exists(video_dir):
            raise HTTPException(status_code=404, detail="Video directory not found")
        
        # Check if video is actively processing
        status = video_processor.get_processing_status(video_id)
        if status and status.get('status') in ['processing', 'extracting_frames', 'creating_annotated_frames'] and not force:
            raise HTTPException(status_code=409, detail="Video is currently being processed. Use force=true to cleanup anyway.")
        
        # List files before deletion
        files_to_remove = []
        for root, dirs, files in os.walk(video_dir):
            for file in files:
                files_to_remove.append(os.path.join(root, file))
        
        # Remove directory and all contents
        shutil.rmtree(video_dir)
        
        # Clean up from active jobs if exists
        if video_id in video_processor.active_jobs:
            del video_processor.active_jobs[video_id]
        
        return {
            "status": "success",
            "message": f"Video {video_id} cleaned up successfully",
            "files_removed": len(files_to_remove),
            "directory_removed": video_dir
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@service.get("/video_list")
async def list_all_videos():
    """
    List all videos in the system
    
    Returns:
        List of all video IDs and their basic info
    """
    try:
        videos_dir = os.path.join("static", "videos")
        
        if not os.path.exists(videos_dir):
            return {"status": "success", "videos": []}
        
        videos = []
        for video_id in os.listdir(videos_dir):
            video_path = os.path.join(videos_dir, video_id)
            if os.path.isdir(video_path):
                
                # Get basic info
                metadata_path = os.path.join(video_path, "metadata.json")
                annotations_path = os.path.join(video_path, "annotations.json")
                
                video_info = {
                    "video_id": video_id,
                    "has_metadata": os.path.exists(metadata_path),
                    "has_annotations": os.path.exists(annotations_path),
                    "processing_status": "unknown"
                }
                
                # Check processing status
                status = video_processor.get_processing_status(video_id)
                if status:
                    video_info["processing_status"] = status.get('status', 'unknown')
                
                # Get metadata if available
                if os.path.exists(metadata_path):
                    try:
                        with open(metadata_path, 'r') as f:
                            metadata = json.load(f)
                            video_info.update({
                                "filename": metadata.get('original_filename', 'unknown'),
                                "duration": metadata.get('duration', 0),
                                "file_size": metadata.get('file_size', 0)
                            })
                    except:
                        pass
                
                videos.append(video_info)
        
        return {
            "status": "success", 
            "total_videos": len(videos),
            "videos": videos
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
