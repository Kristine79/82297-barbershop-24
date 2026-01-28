"""
Adapters for converting detection data to decision signals
"""
from typing import List, Dict, Optional


def pick_primary_detection(detections: List[Dict]) -> Optional[Dict]:
    """
    Select the primary (most severe) detection from a list
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Primary detection or None
    """
    if not detections:
        return None
    
    # Severity ranking
    severity_rank = {"Severe": 3, "Moderate": 2, "Light": 1}
    
    # Sort by severity (descending) then by cost (descending)
    sorted_detections = sorted(
        detections,
        key=lambda d: (severity_rank.get(d["severity"], 0), d["estimated_cost"]),
        reverse=True
    )
    
    return sorted_detections[0]


def detection_to_damage_signal(detection: Dict) -> Dict:
    """
    Convert a detection to a normalized damage signal for decision making
    
    Args:
        detection: Detection dictionary
        
    Returns:
        Normalized damage signal
    """
    if not detection:
        return {
            "damage_type": "None",
            "severity": "None",
            "confidence": 0.0,
            "estimated_cost": 0,
            "area_percentage": 0.0,
            "location": "unknown"
        }
    
    return {
        "damage_type": detection["type"],
        "severity": detection["severity"],
        "confidence": detection["confidence"],
        "estimated_cost": detection["estimated_cost"],
        "area_percentage": detection["area_percentage"],
        "location": detection.get("location", "unknown")
    }


def aggregate_detections(detections: List[Dict]) -> Dict:
    """
    Aggregate multiple detections into summary statistics
    
    Args:
        detections: List of detection dictionaries
        
    Returns:
        Aggregated statistics
    """
    if not detections:
        return {
            "total_count": 0,
            "total_cost": 0,
            "max_severity": "None",
            "avg_confidence": 0.0,
            "damage_types": []
        }
    
    severity_rank = {"Severe": 3, "Moderate": 2, "Light": 1}
    
    total_cost = sum(d["estimated_cost"] for d in detections)
    avg_confidence = sum(d["confidence"] for d in detections) / len(detections)
    max_severity = max(detections, key=lambda d: severity_rank.get(d["severity"], 0))["severity"]
    damage_types = list(set(d["type"] for d in detections))
    
    return {
        "total_count": len(detections),
        "total_cost": total_cost,
        "max_severity": max_severity,
        "avg_confidence": avg_confidence,
        "damage_types": damage_types
    }
