"""
Utility functions for Car Damage Assessment AI
Image processing, validation, reporting, and analysis utilities
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
import pandas as pd
from datetime import datetime
import json
import os
from typing import Union, List, Dict, Tuple, Optional


# Image Processing Functions

def enhance_image(image: Union[np.ndarray, Image.Image], 
                 brightness: float = 1.1, 
                 contrast: float = 1.2, 
                 sharpness: float = 1.1) -> np.ndarray:
    """
    Enhance image quality for better damage detection
    
    Args:
        image: Input image (numpy array or PIL Image)
        brightness: Brightness factor (1.0 = no change)
        contrast: Contrast factor (1.0 = no change)
        sharpness: Sharpness factor (1.0 = no change)
        
    Returns:
        Enhanced image as numpy array (RGB)
    """
    try:
        # Convert to PIL if needed
        if isinstance(image, np.ndarray):
            pil_img = Image.fromarray(image)
        else:
            pil_img = image
        
        # Apply enhancements
        if brightness != 1.0:
            enhancer = ImageEnhance.Brightness(pil_img)
            pil_img = enhancer.enhance(brightness)
        
        if contrast != 1.0:
            enhancer = ImageEnhance.Contrast(pil_img)
            pil_img = enhancer.enhance(contrast)
        
        if sharpness != 1.0:
            enhancer = ImageEnhance.Sharpness(pil_img)
            pil_img = enhancer.enhance(sharpness)
        
        return np.array(pil_img)
    except Exception as e:
        print(f"Error enhancing image: {e}")
        return image if isinstance(image, np.ndarray) else np.array(image)


def preprocess_for_detection(image: np.ndarray, 
                            target_size: Tuple[int, int] = (640, 640), 
                            normalize: bool = True) -> np.ndarray:
    """
    Preprocess image for model inference
    
    Args:
        image: Input image (RGB numpy array)
        target_size: Target size (width, height)
        normalize: Whether to normalize pixel values
        
    Returns:
        Preprocessed image
    """
    try:
        # Resize with padding to maintain aspect ratio
        h, w = image.shape[:2]
        scale = min(target_size[0] / w, target_size[1] / h)
        new_w, new_h = int(w * scale), int(h * scale)
        
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        
        # Create padded image
        padded = np.full((target_size[1], target_size[0], 3), 114, dtype=np.uint8)
        
        # Calculate padding offsets
        pad_x = (target_size[0] - new_w) // 2
        pad_y = (target_size[1] - new_h) // 2
        
        # Place resized image in center
        padded[pad_y:pad_y + new_h, pad_x:pad_x + new_w] = resized
        
        # Normalize if requested
        if normalize:
            padded = padded.astype(np.float32) / 255.0
        
        return padded
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        return image


def resize_image_for_display(image: np.ndarray, 
                            max_width: int = 800, 
                            max_height: int = 600) -> np.ndarray:
    """
    Resize image for display while maintaining aspect ratio
    
    Args:
        image: Input image
        max_width: Maximum width
        max_height: Maximum height
        
    Returns:
        Resized image
    """
    try:
        h, w = image.shape[:2]
        
        # Calculate scale
        scale = min(max_width / w, max_height / h, 1.0)
        
        if scale < 1.0:
            new_w, new_h = int(w * scale), int(h * scale)
            return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
        
        return image
    except Exception as e:
        print(f"Error resizing image: {e}")
        return image


def get_image_metadata(image: Union[str, np.ndarray, Image.Image]) -> Dict:
    """
    Extract metadata from image
    
    Args:
        image: Image file path, numpy array, or PIL Image
        
    Returns:
        Dictionary with metadata
    """
    try:
        if isinstance(image, str):
            pil_img = Image.open(image)
            file_size = os.path.getsize(image)
        elif isinstance(image, np.ndarray):
            pil_img = Image.fromarray(image)
            file_size = image.nbytes
        else:
            pil_img = image
            file_size = 0
        
        width, height = pil_img.size
        
        return {
            "width": width,
            "height": height,
            "format": pil_img.format or "Unknown",
            "mode": pil_img.mode,
            "size_bytes": file_size,
            "size_mb": round(file_size / (1024 * 1024), 2),
            "aspect_ratio": round(width / height, 2) if height > 0 else 0
        }
    except Exception as e:
        print(f"Error getting image metadata: {e}")
        return {}


# Detection & Analysis Functions

def calculate_damage_stats(detections: List[Dict]) -> Dict:
    """
    Calculate comprehensive statistics from detections
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Statistics dictionary
    """
    if not detections:
        return {
            "total_damages": 0,
            "damage_type_distribution": {},
            "severity_distribution": {},
            "average_confidence": 0.0,
            "total_area_affected": 0.0,
            "total_cost": 0,
            "risk_level": "None"
        }
    
    # Count by type
    type_counts = {}
    for d in detections:
        dtype = d.get("type", "Unknown")
        type_counts[dtype] = type_counts.get(dtype, 0) + 1
    
    # Count by severity
    severity_counts = {"Light": 0, "Moderate": 0, "Severe": 0}
    for d in detections:
        severity = d.get("severity", "Light")
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    # Calculate averages
    avg_confidence = sum(d.get("confidence", 0) for d in detections) / len(detections)
    total_area = sum(d.get("area_percentage", 0) for d in detections)
    total_cost = sum(d.get("estimated_cost", 0) for d in detections)
    
    # Determine risk level
    if severity_counts["Severe"] > 0 or total_cost > 2000:
        risk_level = "High"
    elif severity_counts["Moderate"] > 1 or total_cost > 1000:
        risk_level = "Medium"
    else:
        risk_level = "Low"
    
    return {
        "total_damages": len(detections),
        "damage_type_distribution": type_counts,
        "severity_distribution": severity_counts,
        "average_confidence": round(avg_confidence, 2),
        "total_area_affected": round(total_area, 2),
        "total_cost": total_cost,
        "risk_level": risk_level
    }


def calculate_iou(box1: List[int], box2: List[int]) -> float:
    """
    Calculate Intersection over Union between two bounding boxes
    
    Args:
        box1: [x1, y1, x2, y2]
        box2: [x1, y1, x2, y2]
        
    Returns:
        IoU value (0.0 - 1.0)
    """
    try:
        # Calculate intersection
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        if x2 < x1 or y2 < y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        
        # Calculate union
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    except Exception as e:
        print(f"Error calculating IoU: {e}")
        return 0.0


def filter_overlapping_detections(detections: List[Dict], 
                                 iou_threshold: float = 0.5) -> List[Dict]:
    """
    Remove duplicate detections using Non-Maximum Suppression
    
    Args:
        detections: List of detection dictionaries
        iou_threshold: IoU threshold for considering boxes as duplicates
        
    Returns:
        Filtered list of detections
    """
    if not detections:
        return []
    
    # Sort by confidence (descending)
    sorted_detections = sorted(detections, key=lambda d: d.get("confidence", 0), reverse=True)
    
    filtered = []
    
    for detection in sorted_detections:
        bbox = detection.get("bbox", [])
        
        # Check if this detection overlaps significantly with any kept detection
        is_duplicate = False
        for kept in filtered:
            kept_bbox = kept.get("bbox", [])
            if calculate_iou(bbox, kept_bbox) > iou_threshold:
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered.append(detection)
    
    return filtered


def create_confidence_heatmap(detections: List[Dict], 
                             image_shape: Tuple[int, int]) -> np.ndarray:
    """
    Generate confidence heatmap showing detection reliability
    
    Args:
        detections: List of detection dictionaries
        image_shape: (height, width)
        
    Returns:
        Heatmap as numpy array
    """
    try:
        height, width = image_shape
        heatmap = np.zeros((height, width), dtype=np.float32)
        
        for detection in detections:
            bbox = detection.get("bbox", [])
            confidence = detection.get("confidence", 0)
            
            if len(bbox) == 4:
                x1, y1, x2, y2 = bbox
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(width, x2), min(height, y2)
                
                heatmap[y1:y2, x1:x2] = np.maximum(heatmap[y1:y2, x1:x2], confidence)
        
        # Normalize and convert to color
        heatmap_normalized = (heatmap * 255).astype(np.uint8)
        heatmap_color = cv2.applyColorMap(heatmap_normalized, cv2.COLORMAP_JET)
        
        return heatmap_color
    except Exception as e:
        print(f"Error creating heatmap: {e}")
        return np.zeros((image_shape[0], image_shape[1], 3), dtype=np.uint8)


# Reporting Functions

def _calculate_cost_breakdown(detections: List[Dict]) -> Dict:
    """Calculate cost breakdown by damage type and severity"""
    breakdown = {
        "by_type": {},
        "by_severity": {"Light": 0, "Moderate": 0, "Severe": 0}
    }
    
    for d in detections:
        dtype = d.get("type", "Unknown")
        severity = d.get("severity", "Light")
        cost = d.get("estimated_cost", 0)
        
        breakdown["by_type"][dtype] = breakdown["by_type"].get(dtype, 0) + cost
        breakdown["by_severity"][severity] += cost
    
    return breakdown


def _generate_recommendations(detections: List[Dict], stats: Dict) -> Dict:
    """Generate repair recommendations"""
    recommendations = {
        "priority": "Low",
        "immediate_actions": [],
        "repair_sequence": [],
        "preventive_measures": [],
        "estimated_timeline": ""
    }
    
    risk_level = stats.get("risk_level", "Low")
    severity_dist = stats.get("severity_distribution", {})
    
    # Determine priority
    if risk_level == "High" or severity_dist.get("Severe", 0) > 0:
        recommendations["priority"] = "High"
        recommendations["immediate_actions"].append("Schedule immediate inspection")
        recommendations["immediate_actions"].append("Document all damage thoroughly")
        recommendations["estimated_timeline"] = "2-4 weeks"
    elif risk_level == "Medium":
        recommendations["priority"] = "Medium"
        recommendations["immediate_actions"].append("Schedule inspection within 1 week")
        recommendations["estimated_timeline"] = "1-2 weeks"
    else:
        recommendations["priority"] = "Low"
        recommendations["immediate_actions"].append("Schedule inspection at convenience")
        recommendations["estimated_timeline"] = "3-5 days"
    
    # Repair sequence (by severity)
    severe_damages = [d for d in detections if d.get("severity") == "Severe"]
    moderate_damages = [d for d in detections if d.get("severity") == "Moderate"]
    light_damages = [d for d in detections if d.get("severity") == "Light"]
    
    for d in severe_damages:
        recommendations["repair_sequence"].append(f"Repair {d.get('type')} ({d.get('location')})")
    for d in moderate_damages:
        recommendations["repair_sequence"].append(f"Repair {d.get('type')} ({d.get('location')})")
    for d in light_damages:
        recommendations["repair_sequence"].append(f"Repair {d.get('type')} ({d.get('location')})")
    
    # Preventive measures
    recommendations["preventive_measures"] = [
        "Regular vehicle inspections",
        "Protective coating application",
        "Careful parking practices",
        "Prompt repair of minor damage"
    ]
    
    return recommendations


def create_damage_report(detections: List[Dict], 
                        image_info: Dict, 
                        include_recommendations: bool = True) -> Dict:
    """
    Generate comprehensive damage assessment report
    
    Args:
        detections: List of detection dictionaries
        image_info: Image metadata dictionary
        include_recommendations: Whether to include repair recommendations
        
    Returns:
        Complete report dictionary
    """
    stats = calculate_damage_stats(detections)
    cost_breakdown = _calculate_cost_breakdown(detections)
    
    report = {
        "report_metadata": {
            "version": "1.0",
            "timestamp": datetime.now().isoformat(),
            "generated_by": "Car Damage Assessment AI"
        },
        "image_information": image_info,
        "summary": {
            "total_damages": stats["total_damages"],
            "total_cost": stats["total_cost"],
            "risk_level": stats["risk_level"],
            "highest_severity": max(detections, key=lambda d: 
                {"Light": 1, "Moderate": 2, "Severe": 3}.get(d.get("severity", "Light"), 0)
            ).get("severity", "None") if detections else "None"
        },
        "statistics": stats,
        "cost_breakdown": cost_breakdown,
        "detailed_findings": detections
    }
    
    if include_recommendations:
        report["recommendations"] = _generate_recommendations(detections, stats)
    
    return report


# Validation Functions

def validate_image(image_path: str) -> Tuple[bool, str]:
    """
    Validate image suitability for damage detection
    
    Args:
        image_path: Path to image file
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file exists
    if not os.path.exists(image_path):
        return False, "File does not exist"
    
    # Check file size (max 50MB)
    file_size = os.path.getsize(image_path)
    if file_size > 50 * 1024 * 1024:
        return False, "File size exceeds 50MB limit"
    
    # Check if it's a valid image
    try:
        img = Image.open(image_path)
        width, height = img.size
        
        # Check resolution
        if width < 100 or height < 100:
            return False, "Image resolution too low (minimum 100x100)"
        
        if width > 4000 or height > 4000:
            return False, "Image resolution too high (maximum 4000x4000)"
        
        # Check format
        if img.format not in ['JPEG', 'PNG', 'JPG']:
            return False, f"Unsupported format: {img.format}. Use JPEG or PNG"
        
        return True, "Valid"
    
    except Exception as e:
        return False, f"Invalid image file: {str(e)}"


# Data Export Functions

def convert_detections_to_dataframe(detections: List[Dict]) -> pd.DataFrame:
    """
    Convert detection results to pandas DataFrame
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        DataFrame with detection data
    """
    if not detections:
        return pd.DataFrame()
    
    # Flatten bbox for DataFrame
    flattened = []
    for d in detections:
        flat = d.copy()
        bbox = flat.pop("bbox", [0, 0, 0, 0])
        flat["bbox_x1"] = bbox[0]
        flat["bbox_y1"] = bbox[1]
        flat["bbox_x2"] = bbox[2]
        flat["bbox_y2"] = bbox[3]
        flattened.append(flat)
    
    return pd.DataFrame(flattened)


def export_results_to_json(results: Dict, output_path: str) -> bool:
    """
    Export detection results to JSON file
    
    Args:
        results: Results dictionary
        output_path: Output file path
        
    Returns:
        Success status
    """
    try:
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        return True
    except Exception as e:
        print(f"Error exporting to JSON: {e}")
        return False
