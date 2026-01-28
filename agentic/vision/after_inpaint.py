"""
After Inpaint - Generate before/after repair preview using CV inpainting
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple


def make_repaired_preview(image: np.ndarray, 
                          detections: List[Dict], 
                          intensity: float = 0.7) -> Dict:
    """
    Generate repaired preview using CV inpainting
    
    Args:
        image: Original image (RGB numpy array)
        detections: List of damage detections
        intensity: Repair intensity (0.0 - 1.0)
        
    Returns:
        Dictionary with 'after', 'diff', and 'mask' images
    """
    if not detections or image is None:
        return {
            "after": image if image is not None else np.zeros((100, 100, 3), dtype=np.uint8),
            "diff": np.zeros_like(image) if image is not None else np.zeros((100, 100, 3), dtype=np.uint8),
            "mask": np.zeros(image.shape[:2], dtype=np.uint8) if image is not None else np.zeros((100, 100), dtype=np.uint8)
        }
    
    try:
        # Convert to BGR for OpenCV
        img_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Create mask from detections
        mask = np.zeros(image.shape[:2], dtype=np.uint8)
        
        for detection in detections:
            bbox = detection.get("bbox", [])
            if len(bbox) == 4:
                x1, y1, x2, y2 = bbox
                
                # Ensure coordinates are within image bounds
                x1 = max(0, min(x1, image.shape[1] - 1))
                y1 = max(0, min(y1, image.shape[0] - 1))
                x2 = max(0, min(x2, image.shape[1]))
                y2 = max(0, min(y2, image.shape[0]))
                
                # Create elliptical mask for more natural inpainting
                center = ((x1 + x2) // 2, (y1 + y2) // 2)
                axes = ((x2 - x1) // 2, (y2 - y1) // 2)
                
                if axes[0] > 0 and axes[1] > 0:
                    cv2.ellipse(mask, center, axes, 0, 0, 360, 255, -1)
        
        # Apply inpainting
        inpaint_radius = int(3 + intensity * 7)  # 3-10 pixels
        repaired_bgr = cv2.inpaint(img_bgr, mask, inpaint_radius, cv2.INPAINT_TELEA)
        
        # Blend original and repaired based on intensity
        blended_bgr = cv2.addWeighted(img_bgr, 1 - intensity, repaired_bgr, intensity, 0)
        
        # Convert back to RGB
        repaired_rgb = cv2.cvtColor(blended_bgr, cv2.COLOR_BGR2RGB)
        
        # Calculate difference
        diff = cv2.absdiff(image, repaired_rgb)
        
        # Enhance difference for visibility
        diff_enhanced = cv2.convertScaleAbs(diff, alpha=3.0, beta=0)
        
        return {
            "after": repaired_rgb,
            "diff": diff_enhanced,
            "mask": mask
        }
    
    except Exception as e:
        print(f"Error generating repair preview: {e}")
        return {
            "after": image,
            "diff": np.zeros_like(image),
            "mask": np.zeros(image.shape[:2], dtype=np.uint8)
        }


def zoom_to_damage(image: np.ndarray, 
                   bbox: List[int], 
                   padding: int = 20) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
    """
    Zoom to damage area with padding
    
    Args:
        image: Input image
        bbox: Bounding box [x1, y1, x2, y2]
        padding: Padding around bbox in pixels
        
    Returns:
        Tuple of (cropped_image, adjusted_bbox)
    """
    try:
        x1, y1, x2, y2 = bbox
        h, w = image.shape[:2]
        
        # Add padding
        x1_pad = max(0, x1 - padding)
        y1_pad = max(0, y1 - padding)
        x2_pad = min(w, x2 + padding)
        y2_pad = min(h, y2 + padding)
        
        # Crop image
        cropped = image[y1_pad:y2_pad, x1_pad:x2_pad]
        
        # Adjust bbox coordinates to cropped image
        adjusted_bbox = (
            x1 - x1_pad,
            y1 - y1_pad,
            x2 - x1_pad,
            y2 - y1_pad
        )
        
        return cropped, adjusted_bbox
    
    except Exception as e:
        print(f"Error zooming to damage: {e}")
        return image, bbox
