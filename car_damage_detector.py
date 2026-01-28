"""
Car Damage Detection System using YOLOv8
Detects and classifies car damage types: scratches, dents, broken parts, paint damage
"""

import cv2
import numpy as np
from PIL import Image
import os
from typing import Union, List, Dict, Tuple

try:
    from ultralytics import YOLO
    import torch
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("Warning: ultralytics not available. Using demo mode.")


class CarDamageDetector:
    """
    Car damage detection system with YOLOv8 integration
    """
    
    # Damage type mappings
    DAMAGE_TYPES = {
        0: "Scratch",
        1: "Dent",
        2: "Broken Part",
        3: "Paint Damage"
    }
    
    # Base repair costs (USD)
    BASE_COSTS = {
        "Scratch": (100, 800),
        "Dent": (200, 1200),
        "Broken Part": (300, 2000),
        "Paint Damage": (150, 900)
    }
    
    # Severity thresholds (area percentage)
    SEVERITY_THRESHOLDS = {
        "Scratch": {"light": 2, "moderate": 5},
        "Dent": {"light": 3, "moderate": 8},
        "Broken Part": {"light": 1, "moderate": 4},
        "Paint Damage": {"light": 2, "moderate": 6}
    }
    
    # Color codes for visualization (BGR format)
    COLORS = {
        "Scratch": (0, 255, 0),      # Green
        "Dent": (0, 165, 255),        # Orange
        "Broken Part": (0, 0, 255),   # Red
        "Paint Damage": (255, 0, 255) # Magenta
    }
    
    def __init__(self, model_path: str = None, confidence_threshold: float = 0.5):
        """
        Initialize the car damage detector
        
        Args:
            model_path: Path to custom trained model (optional)
            confidence_threshold: Minimum confidence for detections (0.0-1.0)
        """
        self.confidence_threshold = confidence_threshold
        self.model = None
        self.device = self._get_device()
        
        if YOLO_AVAILABLE and model_path and os.path.exists(model_path):
            try:
                self.model = YOLO(model_path)
                self.model.to(self.device)
                print(f"Loaded custom model from {model_path} on {self.device}")
            except Exception as e:
                print(f"Error loading model: {e}. Using demo mode.")
                self.model = None
        elif YOLO_AVAILABLE:
            try:
                # Use base YOLOv8n model for demo
                self.model = YOLO('yolov8n.pt')
                self.model.to(self.device)
                print(f"Loaded YOLOv8n base model on {self.device} (demo mode)")
            except Exception as e:
                print(f"Error loading base model: {e}. Using demo mode.")
                self.model = None
    
    def _get_device(self) -> str:
        """Auto-detect best available device"""
        if not YOLO_AVAILABLE:
            return "cpu"
        
        try:
            import torch
            if torch.cuda.is_available():
                return "cuda"
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return "mps"
        except:
            pass
        return "cpu"
    
    def _preprocess_image(self, image: Union[str, np.ndarray, Image.Image]) -> np.ndarray:
        """
        Preprocess image for detection
        
        Args:
            image: File path, numpy array, or PIL Image
            
        Returns:
            Preprocessed numpy array (RGB)
        """
        if isinstance(image, str):
            img = cv2.imread(image)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        elif isinstance(image, Image.Image):
            img = np.array(image)
            if img.shape[-1] == 4:  # RGBA
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
        elif isinstance(image, np.ndarray):
            img = image.copy()
            if len(img.shape) == 2:  # Grayscale
                img = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            elif img.shape[-1] == 4:  # RGBA
                img = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
        else:
            raise ValueError("Unsupported image type")
        
        return img
    
    def _classify_severity(self, damage_type: str, area_percentage: float) -> str:
        """
        Classify damage severity based on area coverage
        
        Args:
            damage_type: Type of damage
            area_percentage: Percentage of image area affected
            
        Returns:
            Severity level: "Light", "Moderate", or "Severe"
        """
        thresholds = self.SEVERITY_THRESHOLDS.get(damage_type, {"light": 2, "moderate": 5})
        
        if area_percentage < thresholds["light"]:
            return "Light"
        elif area_percentage < thresholds["moderate"]:
            return "Moderate"
        else:
            return "Severe"
    
    def _calculate_cost(self, damage_type: str, area_percentage: float, severity: str) -> int:
        """
        Calculate estimated repair cost
        
        Args:
            damage_type: Type of damage
            area_percentage: Percentage of image area affected
            severity: Severity level
            
        Returns:
            Estimated cost in USD
        """
        base_min, base_max = self.BASE_COSTS.get(damage_type, (100, 500))
        
        # Calculate multiplier based on area
        area_multiplier = 1 + (area_percentage / 10)
        
        # Severity multiplier
        severity_multipliers = {"Light": 1.0, "Moderate": 1.5, "Severe": 2.5}
        severity_multiplier = severity_multipliers.get(severity, 1.0)
        
        # Calculate final cost
        avg_cost = (base_min + base_max) / 2
        final_cost = int(avg_cost * area_multiplier * severity_multiplier)
        
        return final_cost
    
    def _get_location_description(self, bbox: List[int], image_shape: Tuple[int, int]) -> str:
        """
        Get human-readable location description
        
        Args:
            bbox: Bounding box [x1, y1, x2, y2]
            image_shape: (height, width)
            
        Returns:
            Location description (e.g., "upper left")
        """
        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        height, width = image_shape[:2]
        
        # Vertical position
        if center_y < height / 3:
            vertical = "upper"
        elif center_y < 2 * height / 3:
            vertical = "middle"
        else:
            vertical = "lower"
        
        # Horizontal position
        if center_x < width / 3:
            horizontal = "left"
        elif center_x < 2 * width / 3:
            horizontal = "center"
        else:
            horizontal = "right"
        
        return f"{vertical} {horizontal}"
    
    def detect_damage(self, image: Union[str, np.ndarray, Image.Image]) -> Dict:
        """
        Detect damage in car image
        
        Args:
            image: Input image (file path, numpy array, or PIL Image)
            
        Returns:
            Dictionary with detection results
        """
        # Preprocess image
        img = self._preprocess_image(image)
        image_shape = img.shape
        image_area = image_shape[0] * image_shape[1]
        
        damages = []
        
        # If model is available, use it (in demo mode, we'll simulate detections)
        if self.model is not None:
            try:
                results = self.model(img, conf=self.confidence_threshold)
                
                for result in results:
                    boxes = result.boxes
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        conf = float(box.conf[0])
                        cls = int(box.cls[0])
                        
                        # Map class to damage type (for demo, use modulo)
                        damage_type = self.DAMAGE_TYPES.get(cls % 4, "Unknown")
                        
                        # Calculate area
                        bbox_area = (x2 - x1) * (y2 - y1)
                        area_percentage = (bbox_area / image_area) * 100
                        
                        # Classify severity
                        severity = self._classify_severity(damage_type, area_percentage)
                        
                        # Calculate cost
                        cost = self._calculate_cost(damage_type, area_percentage, severity)
                        
                        # Get location
                        location = self._get_location_description([int(x1), int(y1), int(x2), int(y2)], image_shape)
                        
                        damages.append({
                            "type": damage_type,
                            "severity": severity,
                            "confidence": conf,
                            "bbox": [int(x1), int(y1), int(x2), int(y2)],
                            "area_percentage": round(area_percentage, 2),
                            "estimated_cost": cost,
                            "location": location
                        })
            except Exception as e:
                print(f"Detection error: {e}. Using demo detections.")
                damages = self._generate_demo_detections(image_shape)
        else:
            # Demo mode: generate simulated detections
            damages = self._generate_demo_detections(image_shape)
        
        # Calculate totals
        total_cost = sum(d["estimated_cost"] for d in damages)
        highest_severity = "None"
        if damages:
            severity_order = {"Light": 1, "Moderate": 2, "Severe": 3}
            highest_severity = max(damages, key=lambda d: severity_order.get(d["severity"], 0))["severity"]
        
        return {
            "image_shape": image_shape[:2],
            "total_damages": len(damages),
            "damages": damages,
            "total_estimated_cost": total_cost,
            "highest_severity": highest_severity
        }
    
    def _generate_demo_detections(self, image_shape: Tuple[int, int, int]) -> List[Dict]:
        """Generate demo detections for testing"""
        height, width = image_shape[:2]
        image_area = height * width
        
        # Generate 2-4 random detections
        num_detections = np.random.randint(2, 5)
        damages = []
        
        damage_types = list(self.DAMAGE_TYPES.values())
        
        for _ in range(num_detections):
            # Random bounding box
            x1 = np.random.randint(0, width - 100)
            y1 = np.random.randint(0, height - 100)
            w = np.random.randint(50, min(200, width - x1))
            h = np.random.randint(50, min(200, height - y1))
            x2 = x1 + w
            y2 = y1 + h
            
            # Random damage type
            damage_type = np.random.choice(damage_types)
            
            # Calculate area
            bbox_area = w * h
            area_percentage = (bbox_area / image_area) * 100
            
            # Classify severity
            severity = self._classify_severity(damage_type, area_percentage)
            
            # Calculate cost
            cost = self._calculate_cost(damage_type, area_percentage, severity)
            
            # Get location
            location = self._get_location_description([x1, y1, x2, y2], image_shape)
            
            # Random confidence
            confidence = np.random.uniform(0.6, 0.95)
            
            damages.append({
                "type": damage_type,
                "severity": severity,
                "confidence": round(confidence, 2),
                "bbox": [x1, y1, x2, y2],
                "area_percentage": round(area_percentage, 2),
                "estimated_cost": cost,
                "location": location
            })
        
        return damages
    
    def annotate_image(self, image: Union[str, np.ndarray, Image.Image], detections: List[Dict]) -> np.ndarray:
        """
        Annotate image with detection results
        
        Args:
            image: Input image
            detections: List of detection dictionaries
            
        Returns:
            Annotated image (RGB numpy array)
        """
        img = self._preprocess_image(image)
        annotated = img.copy()
        
        for detection in detections:
            bbox = detection["bbox"]
            damage_type = detection["type"]
            severity = detection["severity"]
            confidence = detection["confidence"]
            
            # Get color
            color = self.COLORS.get(damage_type, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(annotated, (bbox[0], bbox[1]), (bbox[2], bbox[3]), color, 2)
            
            # Create label
            label = f"{damage_type} ({severity}) {confidence:.2f}"
            
            # Draw label background
            (label_width, label_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(annotated, (bbox[0], bbox[1] - label_height - 10), 
                         (bbox[0] + label_width, bbox[1]), color, -1)
            
            # Draw label text
            cv2.putText(annotated, label, (bbox[0], bbox[1] - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        return annotated
    
    def batch_detect(self, image_paths: List[str]) -> List[Dict]:
        """
        Batch process multiple images
        
        Args:
            image_paths: List of image file paths
            
        Returns:
            List of detection results
        """
        results = []
        for path in image_paths:
            try:
                result = self.detect_damage(path)
                result["image_path"] = path
                results.append(result)
            except Exception as e:
                print(f"Error processing {path}: {e}")
                results.append({"image_path": path, "error": str(e)})
        
        return results
