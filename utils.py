"""
Utility functions for image processing and statistics
"""
import cv2
import numpy as np
from PIL import Image
from typing import List, Dict


def enhance_image(image: np.ndarray) -> np.ndarray:
    """
    Enhance image quality using various CV techniques
    
    Args:
        image: Input image as numpy array
        
    Returns:
        Enhanced image
    """
    # Convert to LAB color space
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    
    # Split channels
    l, a, b = cv2.split(lab)
    
    # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    
    # Merge channels
    enhanced_lab = cv2.merge([l, a, b])
    
    # Convert back to RGB
    enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2RGB)
    
    # Apply slight sharpening
    kernel = np.array([[-1, -1, -1],
                       [-1,  9, -1],
                       [-1, -1, -1]])
    enhanced = cv2.filter2D(enhanced, -1, kernel)
    
    # Denoise
    enhanced = cv2.fastNlMeansDenoisingColored(enhanced, None, 10, 10, 7, 21)
    
    return enhanced


def calculate_damage_stats(detections: List[Dict]) -> Dict:
    """
    Calculate statistics from damage detections
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Dictionary of statistics
    """
    if not detections:
        return {
            "total_damages": 0,
            "total_cost": 0,
            "avg_confidence": 0,
            "highest_severity": "None",
            "damage_type_counts": {},
            "severity_counts": {}
        }
    
    # Count damage types
    damage_type_counts = {}
    for det in detections:
        dtype = det["type"]
        damage_type_counts[dtype] = damage_type_counts.get(dtype, 0) + 1
    
    # Count severities
    severity_counts = {}
    for det in detections:
        severity = det["severity"]
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Calculate totals
    total_cost = sum(det["estimated_cost"] for det in detections)
    avg_confidence = sum(det["confidence"] for det in detections) / len(detections)
    
    # Get highest severity
    severity_order = {"Severe": 3, "Moderate": 2, "Light": 1}
    severities = [det["severity"] for det in detections]
    highest_severity = max(severities, key=lambda s: severity_order.get(s, 0))
    
    return {
        "total_damages": len(detections),
        "total_cost": total_cost,
        "avg_confidence": avg_confidence,
        "highest_severity": highest_severity,
        "damage_type_counts": damage_type_counts,
        "severity_counts": severity_counts
    }


def create_damage_mask(image_shape: tuple, bbox: List[int], 
                       intensity: float = 1.0) -> np.ndarray:
    """
    Create a binary mask for a damage region
    
    Args:
        image_shape: Shape of the image (height, width)
        bbox: Bounding box [x1, y1, x2, y2]
        intensity: Mask intensity (0.0-1.0)
        
    Returns:
        Binary mask as numpy array
    """
    height, width = image_shape[:2]
    mask = np.zeros((height, width), dtype=np.uint8)
    
    x1, y1, x2, y2 = bbox
    
    # Create elliptical mask for more natural look
    center_x = (x1 + x2) // 2
    center_y = (y1 + y2) // 2
    axes_x = (x2 - x1) // 2
    axes_y = (y2 - y1) // 2
    
    cv2.ellipse(mask, (center_x, center_y), (axes_x, axes_y), 
                0, 0, 360, int(255 * intensity), -1)
    
    return mask


def calculate_repair_area(bbox: List[int], image_shape: tuple) -> float:
    """
    Calculate the repair area as percentage of total image
    
    Args:
        bbox: Bounding box [x1, y1, x2, y2]
        image_shape: Shape of the image (height, width)
        
    Returns:
        Area percentage
    """
    x1, y1, x2, y2 = bbox
    box_area = (x2 - x1) * (y2 - y1)
    total_area = image_shape[0] * image_shape[1]
    
    return (box_area / total_area) * 100


def get_damage_color_code(damage_type: str) -> tuple:
    """
    Get RGB color code for damage type
    
    Args:
        damage_type: Type of damage
        
    Returns:
        RGB color tuple
    """
    colors = {
        "Scratch": (0, 255, 0),
        "Dent": (255, 165, 0),
        "Broken Part": (255, 0, 0),
        "Paint Damage": (255, 0, 255)
    }
    return colors.get(damage_type, (255, 255, 255))


def format_currency(amount: float) -> str:
    """
    Format amount as USD currency
    
    Args:
        amount: Dollar amount
        
    Returns:
        Formatted string
    """
    return f"${amount:,.2f}"


def get_severity_emoji(severity: str) -> str:
    """
    Get emoji for severity level
    
    Args:
        severity: Severity level
        
    Returns:
        Emoji string
    """
    emojis = {
        "Light": "🟢",
        "Moderate": "🟡",
        "Severe": "🔴"
    }
    return emojis.get(severity, "⚪")
