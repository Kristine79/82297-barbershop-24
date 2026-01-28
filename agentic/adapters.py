"""
Adapters for normalizing detection data
Converts various detection formats to standard format
"""

from typing import List, Dict


def normalize_detections(detections: List[Dict]) -> List[Dict]:
    """
    Normalize detection data to standard format
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Normalized detection list
    """
    normalized = []
    
    for detection in detections:
        normalized_item = {
            "type": detection.get("type", "Unknown"),
            "severity": detection.get("severity", "Light"),
            "confidence": float(detection.get("confidence", 0.0)),
            "bbox": detection.get("bbox", [0, 0, 0, 0]),
            "area_percentage": float(detection.get("area_percentage", 0.0)),
            "estimated_cost": int(detection.get("estimated_cost", 0)),
            "location": detection.get("location", "unknown")
        }
        normalized.append(normalized_item)
    
    return normalized


def detection_to_signal(detections: List[Dict]) -> Dict:
    """
    Convert detections to normalized damage signal
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Normalized signal dictionary
    """
    if not detections:
        return {
            "has_damage": False,
            "damage_count": 0,
            "total_cost": 0,
            "max_severity": "None",
            "damage_types": [],
            "confidence": 0.0
        }
    
    damage_types = list(set(d.get("type") for d in detections))
    total_cost = sum(d.get("estimated_cost", 0) for d in detections)
    avg_confidence = sum(d.get("confidence", 0) for d in detections) / len(detections)
    
    # Determine max severity
    severity_order = {"Light": 1, "Moderate": 2, "Severe": 3}
    max_severity = max(detections, key=lambda d: severity_order.get(d.get("severity", "Light"), 0))["severity"]
    
    return {
        "has_damage": True,
        "damage_count": len(detections),
        "total_cost": total_cost,
        "max_severity": max_severity,
        "damage_types": damage_types,
        "confidence": round(avg_confidence, 2)
    }
