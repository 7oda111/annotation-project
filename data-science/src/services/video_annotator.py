import cv2
import os
import uuid
import json
import asyncio
from typing import List, Dict, Tuple, Optional, Any
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import time
import numpy as np

from .main import AutoAnnotate

class VideoProcessor:
    def __init__(self):
        self.active_jobs: Dict[str, Dict] = {}
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.base_storage_path = "static/videos"
        
        # Ensure storage directory exists
        os.makedirs(self.base_storage_path, exist_ok=True)
    
    def _get_video_info(self, video_path: str) -> Dict[str, Any]:
        """Extract basic video information"""
        cap = cv2.VideoCapture(video_path)
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        cap.release()
        
        return {
            "fps": fps,
            "total_frames": total_frames,
            "duration": duration,
            "width": width,
            "height": height
        }
    
    def extract_frames(self, video_path: str, sample_rate: int = 5) -> List[Tuple[Image.Image, int, float]]:
        """
        Extract frames from video with smart sampling
        
        Args:
            video_path: Path to video file
            sample_rate: Extract every Nth frame (default: 5)
        
        Returns:
            List of tuples: (PIL Image, frame_number, timestamp)
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frames = []
        
        for frame_idx in range(0, total_frames, sample_rate):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            
            if not ret:
                break
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            timestamp = frame_idx / fps if fps > 0 else 0
            
            frames.append((pil_image, frame_idx, timestamp))
        
        cap.release()
        print(f"Extracted {len(frames)} frames from {total_frames} total frames")
        return frames
    
    def save_frame_images(self, frames: List[Tuple[Image.Image, int, float]], video_id: str) -> List[str]:
        """Save extracted frames as image files"""
        frames_dir = os.path.join(self.base_storage_path, video_id, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        frame_paths = []
        for pil_image, frame_number, timestamp in frames:
            frame_filename = f"frame_{frame_number:06d}.jpg"
            frame_path = os.path.join(frames_dir, frame_filename)
            pil_image.save(frame_path, "JPEG", quality=95)
            frame_paths.append(frame_path)
        
        print(f"Saved {len(frame_paths)} frame images to {frames_dir}")
        return frame_paths
    
    def draw_annotations_on_frame(self, pil_image: Image.Image, annotations: Dict) -> Image.Image:
        """
        Draw bounding boxes and labels on a frame
        
        Args:
            pil_image: PIL Image to annotate
            annotations: Annotation data with yolo_objects and sam_objects
            
        Returns:
            PIL Image with annotations drawn
        """
        # Create a copy to avoid modifying original
        annotated_image = pil_image.copy()
        draw = ImageDraw.Draw(annotated_image)
        
        # Try to load a font (fallback to default if not available)
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Define colors for different object types
        colors = {
            'yolo': (0, 255, 0),    # Green for known objects
            'sam': (255, 165, 0),   # Orange for unknown objects
            'default': (255, 0, 0)  # Red as fallback
        }
        
        # Draw YOLO objects (known objects)
        yolo_objects = annotations.get('yolo_objects', [])
        for obj in yolo_objects:
            name = obj.get('name', 'unknown')
            confidence = obj.get('confidence', 0)
            box = obj.get('box', [])
            
            if len(box) == 4:
                x1, y1, x2, y2 = box
                color = colors['yolo']
                
                # Draw bounding box
                draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
                
                # Draw label with background
                label = f"{name} ({confidence:.2f})"
                bbox = draw.textbbox((x1, y1), label, font=font)
                draw.rectangle([bbox[0]-2, bbox[1]-2, bbox[2]+2, bbox[3]+2], fill=color)
                draw.text((x1, y1), label, fill=(0, 0, 0), font=font)
        
        # Draw SAM objects (unknown objects)
        sam_objects = annotations.get('sam_objects', [])
        for obj in sam_objects:
            name = obj.get('name', 'unknown')
            segments = obj.get('segments', {})
            
            # If segments have x,y coordinates, draw them
            x_coords = segments.get('x', [])
            y_coords = segments.get('y', [])
            
            if len(x_coords) >= 3 and len(y_coords) >= 3:
                color = colors['sam']
                
                # Create polygon points
                points = list(zip(x_coords, y_coords))
                
                # Draw polygon
                draw.polygon(points, outline=color, width=2)
                
                # Draw label at first point
                if points:
                    x, y = points[0]
                    label = f"{name}"
                    bbox = draw.textbbox((x, y), label, font=font)
                    draw.rectangle([bbox[0]-2, bbox[1]-2, bbox[2]+2, bbox[3]+2], fill=color)
                    draw.text((x, y), label, fill=(0, 0, 0), font=font)
        
        return annotated_image
    
    def save_annotated_frames(self, frames: List[Tuple[Image.Image, int, float]], 
                             annotations_list: List[Dict], video_id: str) -> List[str]:
        """
        Save frames with visual annotations drawn on them
        
        Args:
            frames: List of (PIL_Image, frame_number, timestamp) tuples
            annotations_list: List of annotation data for each frame
            video_id: Video processing ID
            
        Returns:
            List of paths to saved annotated frame images
        """
        annotated_dir = os.path.join(self.base_storage_path, video_id, "annotated_frames")
        os.makedirs(annotated_dir, exist_ok=True)
        
        annotated_paths = []
        
        for i, ((pil_image, frame_number, timestamp), annotations) in enumerate(zip(frames, annotations_list)):
            # Draw annotations on the frame
            annotated_image = self.draw_annotations_on_frame(pil_image, annotations)
            
            # Save annotated frame
            annotated_filename = f"annotated_{frame_number:06d}.jpg"
            annotated_path = os.path.join(annotated_dir, annotated_filename)
            annotated_image.save(annotated_path, "JPEG", quality=95)
            annotated_paths.append(annotated_path)
        
        print(f"Saved {len(annotated_paths)} annotated frames to {annotated_dir}")
        return annotated_paths
    
    def _process_frame_batch(self, frames_batch: List[Tuple[Image.Image, int, float]], 
                           annotator: AutoAnnotate) -> List[Dict]:
        """Process a batch of frames for annotation"""
        results = []
        
        for pil_image, frame_number, timestamp in frames_batch:
            try:
                # Use existing annotator (mock for now)
                annotation_result = annotator.annotate_and_segment(pil_image)
                
                frame_result = {
                    "frame_number": frame_number,
                    "timestamp": timestamp,
                    "annotations": annotation_result,
                    "objects_detected": len(annotation_result.get('yolo_objects', [])) + 
                                     len(annotation_result.get('sam_objects', []))
                }
                results.append(frame_result)
                
            except Exception as e:
                print(f"Error processing frame {frame_number}: {str(e)}")
                results.append({
                    "frame_number": frame_number,
                    "timestamp": timestamp,
                    "error": str(e),
                    "annotations": None
                })
        
        return results
    
    def _process_video_sync(self, video_path: str, video_id: str, options: Dict) -> Dict:
        """Synchronous video processing (runs in background thread)"""
        try:
            # Initialize annotator
            annotator = MockAutoAnnotate()  # Using mock for now
            
            # Update job status
            self.active_jobs[video_id]['status'] = 'extracting_frames'
            self.active_jobs[video_id]['progress'] = 5
            
            # Extract frames
            sample_rate = options.get('sample_rate', 5)
            frames = self.extract_frames(video_path, sample_rate)
            total_frames = len(frames)
            
            # Save raw frame images
            self.active_jobs[video_id]['status'] = 'saving_frames'
            self.active_jobs[video_id]['progress'] = 8
            raw_frame_paths = self.save_frame_images(frames, video_id)
            
            self.active_jobs[video_id]['total_frames'] = total_frames
            self.active_jobs[video_id]['status'] = 'processing_frames'
            self.active_jobs[video_id]['progress'] = 10
            
            # Process frames in batches
            batch_size = options.get('batch_size', 10)
            all_results = []
            
            for i in range(0, total_frames, batch_size):
                batch = frames[i:i + batch_size]
                batch_results = self._process_frame_batch(batch, annotator)
                all_results.extend(batch_results)
                
                # Update progress
                progress = 10 + int((i + len(batch)) / total_frames * 80)  # 10-90%
                self.active_jobs[video_id]['progress'] = progress
                self.active_jobs[video_id]['processed_frames'] = len(all_results)
                
                # Small delay to prevent overwhelming
                time.sleep(0.1)
            
            # Save annotated frames with visual bounding boxes
            self.active_jobs[video_id]['status'] = 'creating_annotated_frames'
            self.active_jobs[video_id]['progress'] = 92
            
            # Extract just the annotations for drawing
            annotations_list = [result.get('annotations', {}) for result in all_results]
            annotated_frame_paths = self.save_annotated_frames(frames, annotations_list, video_id)
            
            # Save results
            self.active_jobs[video_id]['status'] = 'saving_results'
            self.active_jobs[video_id]['progress'] = 95
            
            results_data = {
                "video_id": video_id,
                "total_frames": total_frames,
                "processed_frames": len(all_results),
                "sample_rate": sample_rate,
                "processing_options": options,
                "frames": all_results,
                "file_outputs": {
                    "raw_frame_paths": raw_frame_paths,
                    "annotated_frame_paths": annotated_frame_paths,
                    "total_files_created": len(raw_frame_paths) + len(annotated_frame_paths)
                },
                "summary": {
                    "total_objects": sum(r.get('objects_detected', 0) for r in all_results),
                    "successful_frames": len([r for r in all_results if r.get('error') is None]),
                    "failed_frames": len([r for r in all_results if r.get('error') is not None])
                },
                "completed_at": datetime.now().isoformat()
            }
            
            # Save to file
            results_path = os.path.join(self.base_storage_path, video_id, "annotations.json")
            os.makedirs(os.path.dirname(results_path), exist_ok=True)
            
            with open(results_path, 'w') as f:
                json.dump(results_data, f, indent=2)
            
            # Final status update
            self.active_jobs[video_id]['status'] = 'completed'
            self.active_jobs[video_id]['progress'] = 100
            self.active_jobs[video_id]['results'] = results_data
            
            return results_data
            
        except Exception as e:
            self.active_jobs[video_id]['status'] = 'failed'
            self.active_jobs[video_id]['error'] = str(e)
            print(f"Error processing video {video_id}: {str(e)}")
            raise
    
    async def save_uploaded_video(self, video_file, video_id: str) -> str:
        """Save uploaded video file to storage"""
        try:
            video_dir = os.path.join(self.base_storage_path, video_id)
            os.makedirs(video_dir, exist_ok=True)
            
            video_path = os.path.join(video_dir, "original.mp4")
            print(f"Saving video to: {video_path}")
            
            # Save video file
            contents = await video_file.read()
            print(f"Video file size: {len(contents)} bytes")
            
            with open(video_path, "wb") as f:
                f.write(contents)
            
            # Save metadata
            video_info = self._get_video_info(video_path)
            metadata = {
                "video_id": video_id,
                "original_filename": video_file.filename,
                "file_size": len(contents),
                "uploaded_at": datetime.now().isoformat(),
                **video_info
            }
            
            metadata_path = os.path.join(video_dir, "metadata.json")
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"Video saved successfully: {video_path}")
            return video_path
            
        except Exception as e:
            print(f"Error saving video: {str(e)}")
            raise
    
    async def start_video_processing(self, video_file, options: Dict = None) -> str:
        """Start video processing in background"""
        video_id = str(uuid.uuid4())
        
        if options is None:
            options = {"sample_rate": 5, "batch_size": 10}
        
        # Save video file
        video_path = await self.save_uploaded_video(video_file, video_id)
        
        # Initialize job tracking
        self.active_jobs[video_id] = {
            'status': 'starting',
            'progress': 0,
            'created_at': datetime.now().isoformat(),
            'video_path': video_path,
            'options': options,
            'total_frames': 0,
            'processed_frames': 0
        }
        
        # Start background processing
        future = self.executor.submit(
            self._process_video_sync, video_path, video_id, options
        )
        self.active_jobs[video_id]['future'] = future
        
        return video_id
    
    def get_processing_status(self, video_id: str) -> Optional[Dict]:
        """Get current processing status"""
        if video_id not in self.active_jobs:
            return None
        
        job = self.active_jobs[video_id]
        
        # Check if job is completed
        if 'future' in job and job['future'].done():
            try:
                result = job['future'].result()
                # Keep final status but remove future object
                job.pop('future', None)
                return job
            except Exception as e:
                job['status'] = 'failed'
                job['error'] = str(e)
                job.pop('future', None)
                return job
        
        # Return current status
        return {
            "video_id": video_id,
            "status": job['status'],
            "progress": job['progress'],
            "total_frames": job.get('total_frames', 0),
            "processed_frames": job.get('processed_frames', 0),
            "created_at": job['created_at']
        }
    
    def get_video_results(self, video_id: str) -> Optional[Dict]:
        """Get completed video processing results"""
        if video_id not in self.active_jobs:
            # Try to load from file
            results_path = os.path.join(self.base_storage_path, video_id, "annotations.json")
            if os.path.exists(results_path):
                with open(results_path, 'r') as f:
                    return json.load(f)
            return None
        
        job = self.active_jobs[video_id]
        
        if job['status'] == 'completed':
            return job.get('results')
        
        return None

# Mock annotator class for testing (same as in routes/service.py)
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

# Global video processor instance
video_processor = VideoProcessor()