from ultralytics import YOLO, SAM
from shapely.geometry import Polygon
from shapely.validation import make_valid
import json
import os

class AutoAnnotate:
    def __init__(self, model_size="large", device="auto"):
        self.device = device if device != "auto" else self._detect_device()
        self.model_size = model_size

        yolo_size = {"nano": "n", "small": "s", "medium": "m", "large": "l"}.get(model_size, "l")
        sam_size = {"nano":"t", "small": "s", "medium": "b", "large": "l"}.get(model_size, "l")
        
        yolo_path = f"static/models/yolo11{yolo_size}-seg.pt"
        sam_path = f"static/models/sam2.1_{sam_size}.pt"
        
        if not os.path.exists(yolo_path):
            raise FileNotFoundError(f"YOLO model not found at {yolo_path}")
        if not os.path.exists(sam_path):
            raise FileNotFoundError(f"SAM model not found at {sam_path}")
            
        self.yolo = YOLO(yolo_path)
        self.sam = SAM(sam_path)
    
    def _detect_device(self):
        try:
            import torch
            return "cuda" if torch.cuda.is_available() else "cpu"
        except ImportError:
            return "cpu"

    def annotate_image(self, image):
        return json.loads(self.sam.predict(image, device=self.device)[0].to_json())

    def segment_image(self, image):
        return json.loads(self.yolo.predict(image, device=self.device)[0].to_json())

    @staticmethod
    def safe_polygon(x_coords, y_coords):
        poly = Polygon(list(zip(x_coords, y_coords)))
        if not poly.is_valid:
            poly = poly.buffer(0)  # fixes self-intersections
        if not poly.is_valid:
            poly = make_valid(poly)  # final fallback
        return poly

    def annotate_and_segment(self, image, threshold=0.9):
        try:
            sam_result = self.annotate_image(image)
            yolo_result = self.segment_image(image)

            print(f"YOLO detected {len(yolo_result)} objects.")
            print(f"SAM detected {len(sam_result)} objects.")

            unknown_objs = []
            used_sam_indices = set()

            for known_obj in yolo_result:
                known_obj_polygon = self.safe_polygon(known_obj['segments']["x"], known_obj['segments']["y"])
                
                for i, unknown_obj in enumerate(sam_result):
                    if i in used_sam_indices:
                        continue
                        
                    unknown_obj_polygon = self.safe_polygon(unknown_obj['segments']["x"], unknown_obj['segments']["y"])

                    # IoU calculation
                    if not known_obj_polygon.is_empty and not unknown_obj_polygon.is_empty:
                        intersection_area = known_obj_polygon.intersection(unknown_obj_polygon).area
                        union_area = known_obj_polygon.union(unknown_obj_polygon).area
                        iou = intersection_area / union_area if union_area > 0 else 0

                        if iou >= threshold:
                            used_sam_indices.add(i)

            # Add unused SAM objects as unknown
            for i, sam_obj in enumerate(sam_result):
                if i not in used_sam_indices:
                    sam_obj['name'] = 'unknown'
                    sam_obj['class'] = -1
                    unknown_objs.append(sam_obj)

            return yolo_result + unknown_objs
            
        except Exception as e:
            print(f"Error in annotate_and_segment: {str(e)}")
            raise
