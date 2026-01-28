"""
Repair strategy generation and damage story prediction
"""
from typing import Dict, List
import random


def build_repair_strategies(damage_signal: Dict) -> List[Dict]:
    """
    Generate multiple repair strategy options
    
    Args:
        damage_signal: Damage signal data
        
    Returns:
        List of repair strategy options
    """
    damage_type = damage_signal.get("damage_type", "Unknown")
    severity = damage_signal.get("severity", "Unknown")
    base_cost = damage_signal.get("estimated_cost", 500)
    
    strategies = []
    
    # Strategy 1: Standard Repair
    strategies.append({
        "name": "Standard Repair",
        "summary": "Industry-standard repair using approved methods and materials",
        "risk_level": "Low",
        "eta_days": _get_eta_range(damage_type, severity, "standard"),
        "cost_usd": (int(base_cost * 0.9), int(base_cost * 1.1)),
        "steps": _get_repair_steps(damage_type, "standard"),
        "warranty": "12 months / 12,000 miles",
        "recommended": True
    })
    
    # Strategy 2: Premium Repair
    strategies.append({
        "name": "Premium Repair",
        "summary": "Enhanced repair with OEM parts and extended warranty",
        "risk_level": "Very Low",
        "eta_days": _get_eta_range(damage_type, severity, "premium"),
        "cost_usd": (int(base_cost * 1.3), int(base_cost * 1.6)),
        "steps": _get_repair_steps(damage_type, "premium"),
        "warranty": "24 months / 24,000 miles",
        "recommended": severity == "Severe"
    })
    
    # Strategy 3: Economy Repair (if applicable)
    if severity == "Light":
        strategies.append({
            "name": "Economy Repair",
            "summary": "Cost-effective repair using aftermarket parts where applicable",
            "risk_level": "Medium",
            "eta_days": _get_eta_range(damage_type, severity, "economy"),
            "cost_usd": (int(base_cost * 0.6), int(base_cost * 0.8)),
            "steps": _get_repair_steps(damage_type, "economy"),
            "warranty": "6 months / 6,000 miles",
            "recommended": False
        })
    
    return strategies


def build_damage_story(damage_signal: Dict) -> Dict:
    """
    Generate damage progression story (what happens if not repaired)
    
    Args:
        damage_signal: Damage signal data
        
    Returns:
        Damage story with consequences
    """
    damage_type = damage_signal.get("damage_type", "Unknown")
    severity = damage_signal.get("severity", "Unknown")
    
    stories = {
        "Scratch": {
            "Light": {
                "consequences": [
                    "Clear coat degradation over 3-6 months",
                    "Potential for minor rust formation in exposed areas",
                    "Slight decrease in resale value (2-3%)"
                ],
                "safety_note": "No immediate safety concerns",
                "resale_impact": "Minimal impact if repaired within 6 months"
            },
            "Moderate": {
                "consequences": [
                    "Paint layer exposure leading to rust within 2-4 months",
                    "Spreading of damage due to environmental factors",
                    "Moderate decrease in resale value (5-8%)"
                ],
                "safety_note": "No safety concerns, but cosmetic degradation likely",
                "resale_impact": "Noticeable impact; repair recommended within 3 months"
            },
            "Severe": {
                "consequences": [
                    "Rapid rust formation and spreading (1-2 months)",
                    "Potential structural weakening if deep scratches",
                    "Significant decrease in resale value (10-15%)"
                ],
                "safety_note": "Monitor for structural integrity if scratches are deep",
                "resale_impact": "Significant impact; immediate repair recommended"
            }
        },
        "Dent": {
            "Light": {
                "consequences": [
                    "Permanent shape deformation if not addressed",
                    "Potential paint cracking around dent edges",
                    "Minor resale value impact (3-5%)"
                ],
                "safety_note": "No safety concerns for cosmetic dents",
                "resale_impact": "Moderate impact; PDR effective if done soon"
            },
            "Moderate": {
                "consequences": [
                    "Paint cracking and chipping around deformation",
                    "Possible water intrusion if seals compromised",
                    "Moderate resale value impact (8-12%)"
                ],
                "safety_note": "Check for structural damage if near critical areas",
                "resale_impact": "Significant impact; repair within 2 months recommended"
            },
            "Severe": {
                "consequences": [
                    "Structural integrity compromise possible",
                    "Paint system failure and rust formation",
                    "Major resale value impact (15-25%)"
                ],
                "safety_note": "⚠️ Structural inspection required immediately",
                "resale_impact": "Severe impact; immediate professional repair required"
            }
        },
        "Broken Part": {
            "Light": {
                "consequences": [
                    "Reduced functionality of affected component",
                    "Potential for further damage to adjacent parts",
                    "Moderate resale value impact (10-15%)"
                ],
                "safety_note": "Depends on component; assess safety-critical status",
                "resale_impact": "Significant impact; replacement recommended"
            },
            "Moderate": {
                "consequences": [
                    "Complete component failure likely within weeks",
                    "Risk of damage to connected systems",
                    "Major resale value impact (20-30%)"
                ],
                "safety_note": "⚠️ May affect vehicle safety systems",
                "resale_impact": "Major impact; immediate replacement required"
            },
            "Severe": {
                "consequences": [
                    "Immediate component failure and safety risk",
                    "Cascading damage to other vehicle systems",
                    "Severe resale value impact (30-50%)"
                ],
                "safety_note": "🚨 CRITICAL: Vehicle may be unsafe to operate",
                "resale_impact": "Severe impact; immediate professional attention required"
            }
        },
        "Paint Damage": {
            "Light": {
                "consequences": [
                    "Clear coat failure within 2-4 months",
                    "UV damage to underlying paint layers",
                    "Minor resale value impact (2-4%)"
                ],
                "safety_note": "No safety concerns",
                "resale_impact": "Minor impact; repair within 6 months recommended"
            },
            "Moderate": {
                "consequences": [
                    "Base coat exposure and oxidation",
                    "Rust formation if primer exposed",
                    "Moderate resale value impact (6-10%)"
                ],
                "safety_note": "No safety concerns, but monitor for rust",
                "resale_impact": "Moderate impact; repair within 3 months recommended"
            },
            "Severe": {
                "consequences": [
                    "Rapid rust formation and spreading",
                    "Potential body panel deterioration",
                    "Significant resale value impact (12-18%)"
                ],
                "safety_note": "Monitor for structural rust development",
                "resale_impact": "Significant impact; immediate repair recommended"
            }
        }
    }
    
    story_data = stories.get(damage_type, {}).get(severity, {
        "consequences": ["Unknown damage progression"],
        "safety_note": "Assessment required",
        "resale_impact": "Unknown"
    })
    
    return {
        "severity": severity,
        "damage_type": damage_type,
        "confidence": damage_signal.get("confidence", 0.0),
        "consequences": story_data["consequences"],
        "safety_note": story_data["safety_note"],
        "resale_impact": story_data["resale_impact"]
    }


def _get_eta_range(damage_type: str, severity: str, strategy: str) -> tuple:
    """Get estimated time range for repair"""
    base_days = {
        "Scratch": {"Light": 1, "Moderate": 2, "Severe": 3},
        "Dent": {"Light": 2, "Moderate": 3, "Severe": 5},
        "Broken Part": {"Light": 3, "Moderate": 5, "Severe": 7},
        "Paint Damage": {"Light": 2, "Moderate": 3, "Severe": 4}
    }
    
    base = base_days.get(damage_type, {}).get(severity, 3)
    
    # Adjust for strategy
    if strategy == "premium":
        base = int(base * 1.2)
    elif strategy == "economy":
        base = int(base * 0.8)
    
    return (base, base + 2)


def _get_repair_steps(damage_type: str, strategy: str) -> List[str]:
    """Get repair steps for damage type and strategy"""
    steps = {
        "Scratch": {
            "standard": [
                "Clean and degrease affected area",
                "Sand and smooth damaged surface",
                "Apply primer if needed",
                "Color-match and apply paint",
                "Apply clear coat and polish"
            ],
            "premium": [
                "Professional surface preparation",
                "OEM paint color matching",
                "Multi-layer paint application",
                "UV-cured clear coat",
                "Professional detailing and polish"
            ],
            "economy": [
                "Basic surface cleaning",
                "Touch-up paint application",
                "Clear coat spray",
                "Basic buffing"
            ]
        },
        "Dent": {
            "standard": [
                "Assess paint integrity",
                "Paintless dent repair (PDR) if possible",
                "Body filler application if needed",
                "Sand and smooth surface",
                "Repaint and finish"
            ],
            "premium": [
                "Advanced PDR techniques",
                "OEM-spec body filler if needed",
                "Professional paint matching",
                "Multi-stage finishing",
                "Quality inspection and warranty"
            ],
            "economy": [
                "Basic PDR attempt",
                "Standard body filler",
                "Touch-up paint",
                "Basic finishing"
            ]
        },
        "Broken Part": {
            "standard": [
                "Remove damaged component",
                "Source quality replacement part",
                "Install and align new part",
                "Test functionality",
                "Final inspection"
            ],
            "premium": [
                "Remove damaged component",
                "Source OEM replacement part",
                "Professional installation",
                "Comprehensive testing",
                "Extended warranty coverage"
            ],
            "economy": [
                "Remove damaged component",
                "Source aftermarket part",
                "Basic installation",
                "Functional testing"
            ]
        },
        "Paint Damage": {
            "standard": [
                "Surface preparation and masking",
                "Primer application if needed",
                "Color-matched paint application",
                "Clear coat application",
                "Curing and polishing"
            ],
            "premium": [
                "Professional surface prep",
                "OEM paint system",
                "Multi-layer application",
                "UV-cured finish",
                "Professional detailing"
            ],
            "economy": [
                "Basic prep and masking",
                "Touch-up paint",
                "Spray clear coat",
                "Basic finishing"
            ]
        }
    }
    
    return steps.get(damage_type, {}).get(strategy, ["Assess damage", "Perform repair", "Quality check"])
