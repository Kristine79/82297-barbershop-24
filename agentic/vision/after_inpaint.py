"""
Before/After repair preview generation using CV inpainting
"""
import cv2
import numpy as np
from typing import Dict, Tuple


def make_repaired_after_preview(before_rgb: np.ndarray, primary_detection: Dict, 
                                intensity: float = 0.8) -> Dict:
    """
    Generate AI-powered repair preview using CV inpainting
    
    Args:
        before_rgb: Original image in RGB format
        primary_detection: Primary damage detection with bbox
        intensity: Repair intensity (0.0-1.0)
        
    Returns:
        Dictionary with after image, diff, and mask
    """
    # Get bounding box
    bbox = primary_detection.get("bbox", [0, 0, 100, 100])
    x1, y1, x2, y2 = bbox
    
    # Create mask for damaged area
    mask = np.zeros(before_rgb.shape[:2], dtype=np.uint8)
    
    # Create elliptical mask for more natural look
    center_x = (x1 + x2) // 2
    center_y = (y1 + y2) // 2
    axes_x = (x2 - x1) // 2
    axes_y = (y2 - y1) // 2
    
    cv2.ellipse(mask, (center_x, center_y), (axes_x, axes_y), 
                0, 0, 360, 255, -1)
    
    # Apply intensity to mask
    mask = (mask * intensity).astype(np.uint8)
    
    # Convert RGB to BGR for OpenCV
    before_bgr = cv2.cvtColor(before_rgb, cv2.COLOR_RGB2BGR)
    
    # Apply inpainting to simulate repair
    inpainted_bgr = cv2.inpaint(before_bgr, mask, 3, cv2.INPAINT_TELEA)
    
    # Convert back to RGB
    after_rgb = cv2.cvtColor(inpainted_bgr, cv2.COLOR_BGR2RGB)
    
    # Calculate difference
    diff = cv2.absdiff(before_rgb, after_rgb)
    
    # Enhance difference for visualization
    diff = cv2.convertScaleAbs(diff, alpha=2.0, beta=0)
    
    return {
        "after": after_rgb,
        "diff": diff,
        "mask": mask
    }


def create_comparison_view(before: np.ndarray, after: np.ndarray, 
                          bbox: list) -> np.ndarray:
    """
    Create side-by-side comparison with zoom on damage area
    
    Args:
        before: Before image
        after: After image
        bbox: Bounding box [x1, y1, x2, y2]
        
    Returns:
        Comparison image
    """
    x1, y1, x2, y2 = bbox
    
    # Add padding to bbox
    padding = 20
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(before.shape[1], x2 + padding)
    y2 = min(before.shape[0], y2 + padding)
    
    # Extract zoomed regions
    before_zoom = before[y1:y2, x1:x2]
    after_zoom = after[y1:y2, x1:x2]
    
    # Resize to consistent size
    target_size = (300, 300)
    before_zoom = cv2.resize(before_zoom, target_size)
    after_zoom = cv2.resize(after_zoom, target_size)
    
    # Create side-by-side comparison
    comparison = np.hstack([before_zoom, after_zoom])
    
    # Add labels
    comparison = add_labels(comparison, ["Before", "After"])
    
    return comparison


def add_labels(image: np.ndarray, labels: list) -> np.ndarray:
    """Add text labels to image"""
    labeled = image.copy()
    height, width = labeled.shape[:2]
    
    # Add labels at top
    for i, label in enumerate(labels):
        x_pos = (width // len(labels)) * i + 20
        cv2.putText(labeled, label, (x_pos, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(labeled, label, (x_pos, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 1)
    
    return labeled


def create_mask_overlay(image: np.ndarray, mask: np.ndarray, 
                       color: Tuple[int, int, int] = (255, 0, 0)) -> np.ndarray:
    """
    Create image with mask overlay
    
    Args:
        image: Original image
        mask: Binary mask
        color: Overlay color (RGB)
        
    Returns:
        Image with mask overlay
    """
    overlay = image.copy()
    
    # Create colored mask
    colored_mask = np.zeros_like(image)
    colored_mask[mask > 0] = color
    
    # Blend with original image
    alpha = 0.3
    overlay = cv2.addWeighted(overlay, 1 - alpha, colored_mask, alpha, 0)
    
    return overlay
