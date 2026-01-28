"""
Car Damage Detection System
Simulates YOLO-based damage detection for demonstration purposes
"""
import cv2
import numpy as np
from PIL import Image
import random
from typing import List, Dict, Union, Tuple


class CarDamageDetector:
    """
    Car damage detection system with YOLO-compatible interface
    """
    
    DAMAGE_TYPES = ["Scratch", "Dent", "Broken Part", "Paint Damage"]
    SEVERITY_LEVELS = ["Light", "Moderate", "Severe"]
    
    # Color mapping for visualization (BGR format for OpenCV)
    COLORS = {
        "Scratch": (0, 255, 0),        # Green
        "Dent": (0, 165, 255),          # Orange
        "Broken Part": (0, 0, 255),     # Red
        "Paint Damage": (255, 0, 255)   # Magenta
    }
    
    # Base repair costs (USD)
    BASE_COSTS = {
        "Scratch": {"Light": 100, "Moderate": 400, "Severe": 800},
        "Dent": {"Light": 200, "Moderate": 600, "Severe": 1200},
        "Broken Part": {"Light": 300, "Moderate": 1000, "Severe": 2000},
        "Paint Damage": {"Light": 150, "Moderate": 450, "Severe": 900}
    }
    
    # Severity thresholds by area percentage
    SEVERITY_THRESHOLDS = {
        "Scratch": {"Light": 5, "Moderate": 15},
        "Dent": {"Light": 3, "Moderate": 10},
        "Broken Part": {"Light": 2, "Moderate": 8},
        "Paint Damage": {"Light": 4, "Moderate": 12}
    }
    
    def __init__(self, confidence_threshold: float = 0.5):
        """
        Initialize the damage detector
        
        Args:
            confidence_threshold: Minimum confidence for detections (0.0-1.0)
        """
        self.confidence_threshold = confidence_threshold
        
    def detect_damage(self, image: Union[str, np.ndarray, Image.Image]) -> Dict:
        """
        Detect damage in a car image
        
        Args:
            image: Input image (file path, numpy array, or PIL Image)
            
        Returns:
            Dictionary containing detection results
        """
        # Preprocess image
        img_array = self._preprocess_image(image)
        height, width = img_array.shape[:2]
        
        # Simulate damage detection (in production, this would use a trained YOLO model)
        detections = self._simulate_detections(width, height)
        
        # Calculate statistics
        total_cost = sum(d["estimated_cost"] for d in detections)
        severities = [d["severity"] for d in detections]
        highest_severity = self._get_highest_severity(severities)
        
        return {
            "image_shape": (height, width),
            "total_damages": len(detections),
            "damages": detections,
            "total_estimated_cost": total_cost,
            "highest_severity": highest_severity
        }
    
    def annotate_image(self, image: Union[np.ndarray, Image.Image], 
                      detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes and labels on image
        
        Args:
            image: Input image
            detections: List of detection dictionaries
            
        Returns:
            Annotated image as numpy array
        """
        # Convert to numpy array if needed
        if isinstance(image, Image.Image):
            img_array = np.array(image)
        else:
            img_array = image.copy()
        
        # Convert RGB to BGR for OpenCV
        if len(img_array.shape) == 3 and img_array.shape[2] == 3:
            img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        # Draw each detection
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            damage_type = det["type"]
            severity = det["severity"]
            confidence = det["confidence"]
            
            # Get color for this damage type
            color = self.COLORS.get(damage_type, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(img_array, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label
            label = f"{damage_type} ({severity})"
            if confidence:
                label += f" {confidence:.2f}"
            
            # Draw label background
            (label_width, label_height), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            cv2.rectangle(
                img_array, 
                (x1, y1 - label_height - 10), 
                (x1 + label_width, y1), 
                color, 
                -1
            )
            
            # Draw label text
            cv2.putText(
                img_array, 
                label, 
                (x1, y1 - 5), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.5, 
                (0, 0, 0), 
                1
            )
        
        # Convert back to RGB
        img_array = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)
        
        return img_array
    
    def _preprocess_image(self, image: Union[str, np.ndarray, Image.Image]) -> np.ndarray:
        """Convert various image formats to numpy array"""
        if isinstance(image, str):
            # Load from file path
            img = cv2.imread(image)
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        elif isinstance(image, Image.Image):
            # Convert PIL Image to numpy
            img = np.array(image)
        else:
            # Already numpy array
            img = image
        
        return img
    
    def _simulate_detections(self, width: int, height: int) -> List[Dict]:
        """
        Simulate damage detections for demonstration
        In production, this would be replaced with actual YOLO inference
        """
        # Generate 1-4 random detections
        num_detections = random.randint(1, 4)
        detections = []
        
        for _ in range(num_detections):
            # Random damage type
            damage_type = random.choice(self.DAMAGE_TYPES)
            
            # Random bounding box
            box_width = random.randint(width // 8, width // 3)
            box_height = random.randint(height // 8, height // 3)
            x1 = random.randint(0, width - box_width)
            y1 = random.randint(0, height - box_height)
            x2 = x1 + box_width
            y2 = y1 + box_height
            
            # Calculate area percentage
            box_area = box_width * box_height
            total_area = width * height
            area_percentage = (box_area / total_area) * 100
            
            # Determine severity based on area
            severity = self._calculate_severity(damage_type, area_percentage)
            
            # Estimate cost
            estimated_cost = self.BASE_COSTS[damage_type][severity]
            # Add some randomness
            estimated_cost = int(estimated_cost * random.uniform(0.8, 1.2))
            
            # Random confidence
            confidence = random.uniform(self.confidence_threshold, 1.0)
            
            # Determine location
            location = self._get_location_description(x1, y1, x2, y2, width, height)
            
            detections.append({
                "type": damage_type,
                "severity": severity,
                "confidence": confidence,
                "bbox": [x1, y1, x2, y2],
                "area_percentage": round(area_percentage, 2),
                "estimated_cost": estimated_cost,
                "location": location
            })
        
        return detections
    
    def _calculate_severity(self, damage_type: str, area_percentage: float) -> str:
        """Calculate severity based on damage type and area"""
        thresholds = self.SEVERITY_THRESHOLDS[damage_type]
        
        if area_percentage < thresholds["Light"]:
            return "Light"
        elif area_percentage < thresholds["Moderate"]:
            return "Moderate"
        else:
            return "Severe"
    
    def _get_location_description(self, x1: int, y1: int, x2: int, y2: int, 
                                  width: int, height: int) -> str:
        """Get human-readable location description"""
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        # Vertical position
        if center_y < height / 3:
            v_pos = "upper"
        elif center_y < 2 * height / 3:
            v_pos = "middle"
        else:
            v_pos = "lower"
        
        # Horizontal position
        if center_x < width / 3:
            h_pos = "left"
        elif center_x < 2 * width / 3:
            h_pos = "center"
        else:
            h_pos = "right"
        
        return f"{v_pos} {h_pos}"
    
    def _get_highest_severity(self, severities: List[str]) -> str:
        """Get the highest severity level from a list"""
        if not severities:
            return "None"
        
        severity_order = {"Severe": 3, "Moderate": 2, "Light": 1}
        return max(severities, key=lambda s: severity_order.get(s, 0))


def demo_damage_detection(image: Image.Image) -> Tuple[Image.Image, List[Dict]]:
    """
    Convenience function for demo damage detection
    
    Args:
        image: PIL Image
        
    Returns:
        Tuple of (annotated_image, detections)
    """
    detector = CarDamageDetector(confidence_threshold=0.5)
    
    # Detect damage
    results = detector.detect_damage(image)
    detections = results["damages"]
    
    # Annotate image
    annotated = detector.annotate_image(image, detections)
    annotated_pil = Image.fromarray(annotated)
    
    return annotated_pil, detections
