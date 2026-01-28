"""
Repair Strategies - Generate repair strategy recommendations
"""

from typing import List, Dict


def build_repair_strategies(detections: List[Dict]) -> List[Dict]:
    """
    Build repair strategy recommendations
    
    Args:
        detections: List of damage detections
        
    Returns:
        List of repair strategy dictionaries
    """
    if not detections:
        return []
    
    strategies = []
    
    # Analyze damage
    total_cost = sum(d.get("estimated_cost", 0) for d in detections)
    damage_types = [d.get("type") for d in detections]
    severities = [d.get("severity") for d in detections]
    
    has_severe = "Severe" in severities
    has_broken_parts = "Broken Part" in damage_types
    
    # Strategy 1: Professional Full Repair (Recommended)
    strategies.append({
        "name": "Professional Full Repair",
        "risk_level": "Low",
        "recommended": True,
        "summary": "Complete professional repair at certified body shop with warranty",
        "eta_days": [5, 10] if not has_broken_parts else [10, 20],
        "cost_usd": [int(total_cost * 0.9), int(total_cost * 1.2)],
        "steps": [
            "Schedule appointment at certified repair facility",
            "Complete damage assessment and finalize quote",
            "Order any necessary replacement parts",
            "Perform bodywork and paint repairs",
            "Quality inspection and warranty documentation",
            "Final detailing and customer pickup"
        ],
        "pros": [
            "Highest quality repair",
            "Warranty coverage included",
            "Maintains vehicle value",
            "Insurance approved"
        ],
        "cons": [
            "Higher cost",
            "Longer repair time",
            "Vehicle out of service"
        ]
    })
    
    # Strategy 2: Economy Repair (if applicable)
    if total_cost < 1500 and not has_broken_parts:
        strategies.append({
            "name": "Economy Repair",
            "risk_level": "Medium",
            "recommended": False,
            "summary": "Budget-friendly repair focusing on functionality over aesthetics",
            "eta_days": [3, 7],
            "cost_usd": [int(total_cost * 0.5), int(total_cost * 0.7)],
            "steps": [
                "Find local independent repair shop",
                "Negotiate pricing for essential repairs only",
                "Use aftermarket or used parts where possible",
                "Focus on structural and functional repairs",
                "Skip cosmetic perfection for cost savings"
            ],
            "pros": [
                "Lower cost",
                "Faster turnaround",
                "Good for older vehicles"
            ],
            "cons": [
                "May not match original finish",
                "Limited or no warranty",
                "Could affect resale value",
                "May not be insurance approved"
            ]
        })
    
    # Strategy 3: DIY Repair (if minor damage only)
    if not has_severe and not has_broken_parts and total_cost < 500:
        strategies.append({
            "name": "DIY Repair Kit",
            "risk_level": "High",
            "recommended": False,
            "summary": "Self-repair using consumer-grade repair kits and tools",
            "eta_days": [1, 3],
            "cost_usd": [50, 200],
            "steps": [
                "Purchase appropriate repair kit (scratch remover, dent puller, touch-up paint)",
                "Clean and prepare damaged areas thoroughly",
                "Follow kit instructions carefully",
                "Apply repairs in controlled environment",
                "Allow proper curing time",
                "Evaluate results and consider professional help if needed"
            ],
            "pros": [
                "Lowest cost option",
                "Immediate action possible",
                "Learn new skills",
                "Good for very minor damage"
            ],
            "cons": [
                "Results may be subpar",
                "Risk of making damage worse",
                "No warranty",
                "Time-consuming",
                "May void insurance claim"
            ]
        })
    
    # Strategy 4: Paintless Dent Repair (if applicable)
    if "Dent" in damage_types and "Severe" not in severities:
        dent_cost = sum(d.get("estimated_cost", 0) for d in detections if d.get("type") == "Dent")
        strategies.append({
            "name": "Paintless Dent Repair (PDR)",
            "risk_level": "Low",
            "recommended": True,
            "summary": "Specialized technique for removing dents without repainting",
            "eta_days": [1, 3],
            "cost_usd": [int(dent_cost * 0.4), int(dent_cost * 0.6)],
            "steps": [
                "Find certified PDR specialist",
                "Assess dent accessibility and paint condition",
                "Use specialized tools to massage dent from behind",
                "Preserve original paint finish",
                "Quick turnaround, often same-day service"
            ],
            "pros": [
                "Preserves original paint",
                "Much faster than traditional repair",
                "Lower cost",
                "Maintains vehicle value",
                "Environmentally friendly"
            ],
            "cons": [
                "Only works for certain dent types",
                "Requires paint to be intact",
                "Not suitable for creased or sharp dents",
                "Limited availability in some areas"
            ]
        })
    
    # Strategy 5: Insurance Claim (if cost justifies)
    if total_cost > 1000:
        strategies.append({
            "name": "Insurance Claim Filing",
            "risk_level": "Low",
            "recommended": True,
            "summary": "File comprehensive insurance claim for full coverage repair",
            "eta_days": [10, 21],
            "cost_usd": [250, 1000],  # Deductible range
            "steps": [
                "Contact insurance company and file claim",
                "Provide all documentation and photos",
                "Get damage assessment from insurance adjuster",
                "Choose from approved repair facilities",
                "Pay deductible and authorize repairs",
                "Insurance covers remaining costs",
                "Receive repaired vehicle with documentation"
            ],
            "pros": [
                "Major cost savings (after deductible)",
                "Professional repair guaranteed",
                "Warranty included",
                "Proper documentation for records"
            ],
            "cons": [
                "May increase future premiums",
                "Deductible payment required",
                "Longer process with paperwork",
                "Claim goes on record"
            ]
        })
    
    return strategies
