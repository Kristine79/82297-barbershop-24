"""
Explainer - Generates customer-friendly explanations and damage stories
"""

from typing import Dict, List


def build_customer_explanation(decision: Dict, detections: List[Dict]) -> Dict:
    """
    Build customer-friendly explanation of decision
    
    Args:
        decision: Decision dictionary from agent
        detections: List of damage detections
        
    Returns:
        Explanation dictionary
    """
    action = decision.get("action", "HUMAN_REVIEW")
    reason = decision.get("reason", "")
    metrics = decision.get("metrics", {})
    
    # Build summary
    if action == "AUTO_APPROVE":
        summary = "✅ Your claim has been automatically approved! The damage is minor and straightforward to repair."
    elif action == "HUMAN_REVIEW":
        summary = "⚠️ Your claim requires a quick review by our team. We'll get back to you within 24 hours."
    else:  # ESCALATE
        summary = "🔺 Your claim requires specialist assessment due to the complexity or severity of the damage."
    
    # Build why bullets
    why_bullets = []
    
    if detections:
        damage_count = len(detections)
        total_cost = metrics.get("total_cost", 0)
        
        why_bullets.append(f"We detected {damage_count} damage area(s) on your vehicle")
        why_bullets.append(f"Estimated repair cost: ${total_cost:,}")
        
        if action == "AUTO_APPROVE":
            why_bullets.append("All damage is minor and within auto-approval limits")
            why_bullets.append("High confidence in damage assessment")
        elif action == "ESCALATE":
            if metrics.get("severe_damages", 0) > 0:
                why_bullets.append("Contains severe damage requiring expert evaluation")
            if total_cost >= 2000:
                why_bullets.append("Repair cost requires senior approval")
        else:
            why_bullets.append("Additional verification needed for accuracy")
    
    # Build next steps
    next_steps = []
    
    if action == "AUTO_APPROVE":
        next_steps = [
            "We'll create a repair ticket and send you the details",
            "You can schedule your repair appointment online",
            "Approved repair shops will be notified",
            "You'll receive a confirmation email within 1 hour"
        ]
    elif action == "HUMAN_REVIEW":
        next_steps = [
            "Our team will review your case within 24 hours",
            "We may contact you for additional photos or information",
            "You'll receive an email with the decision",
            "Keep your claim reference number handy"
        ]
    else:  # ESCALATE
        next_steps = [
            "A senior assessor will be assigned to your case",
            "We may schedule an in-person inspection",
            "You'll receive a detailed assessment within 2-3 business days",
            "We'll keep you updated throughout the process"
        ]
    
    return {
        "summary": summary,
        "why": why_bullets,
        "next_steps": next_steps,
        "policy_references": decision.get("policy_references", [])
    }


def build_damage_story(detections: List[Dict]) -> Dict:
    """
    Build narrative story about the damage
    
    Args:
        detections: List of damage detections
        
    Returns:
        Story dictionary
    """
    if not detections:
        return {
            "overview": "No damage detected on the vehicle.",
            "severity_analysis": "Vehicle appears to be in good condition.",
            "consequences": [],
            "safety_notes": [],
            "resale_impact": "No impact on resale value."
        }
    
    # Analyze damage composition
    damage_types = [d.get("type") for d in detections]
    severities = [d.get("severity") for d in detections]
    total_cost = sum(d.get("estimated_cost", 0) for d in detections)
    
    severe_count = severities.count("Severe")
    moderate_count = severities.count("Moderate")
    light_count = severities.count("Light")
    
    # Build overview
    overview = f"Your vehicle has {len(detections)} damage area(s) detected. "
    
    if severe_count > 0:
        overview += f"This includes {severe_count} severe damage(s) that require immediate attention. "
    elif moderate_count > 0:
        overview += f"The damage is moderate and should be repaired soon to prevent worsening. "
    else:
        overview += "The damage is relatively minor but should still be addressed. "
    
    # Severity analysis
    severity_analysis = ""
    
    if "Broken Part" in damage_types:
        severity_analysis = "Broken parts can affect vehicle safety and functionality. Immediate repair is recommended."
    elif severe_count > 0:
        severity_analysis = "Severe damage can lead to rust, structural issues, and decreased vehicle value if left unrepaired."
    elif moderate_count > 0:
        severity_analysis = "Moderate damage should be repaired within a few weeks to prevent deterioration."
    else:
        severity_analysis = "Light damage is primarily cosmetic but can worsen over time if exposed to elements."
    
    # Consequences timeline
    consequences = []
    
    if severe_count > 0 or "Broken Part" in damage_types:
        consequences.append("Immediate: Potential safety hazards and functionality issues")
        consequences.append("1-2 weeks: Risk of water damage and rust formation")
        consequences.append("1-3 months: Structural integrity may be compromised")
        consequences.append("6+ months: Significant decrease in vehicle value")
    elif moderate_count > 0:
        consequences.append("1-2 weeks: Paint damage may spread")
        consequences.append("1-3 months: Rust may begin to form")
        consequences.append("6+ months: Repair costs may increase significantly")
    else:
        consequences.append("1-3 months: Cosmetic appearance may worsen")
        consequences.append("6+ months: Minor rust spots may develop")
        consequences.append("1+ year: Resale value may be affected")
    
    # Safety notes
    safety_notes = []
    
    if "Broken Part" in damage_types:
        safety_notes.append("⚠️ Broken parts may affect vehicle safety - avoid driving until inspected")
    
    if severe_count > 0:
        safety_notes.append("⚠️ Severe damage should be inspected by a professional immediately")
    
    if any("Dent" in dt for dt in damage_types):
        safety_notes.append("Check for any impact on vehicle alignment or handling")
    
    if not safety_notes:
        safety_notes.append("✓ No immediate safety concerns identified")
    
    # Resale impact
    if total_cost > 1500 or severe_count > 0:
        resale_impact = f"Significant impact: Unrepaired damage could reduce resale value by ${total_cost * 2}-${total_cost * 3}"
    elif total_cost > 500:
        resale_impact = f"Moderate impact: May reduce resale value by ${total_cost}-${total_cost * 2}"
    else:
        resale_impact = f"Minor impact: Likely to reduce resale value by ${total_cost // 2}-${total_cost}"
    
    return {
        "overview": overview,
        "severity_analysis": severity_analysis,
        "consequences": consequences,
        "safety_notes": safety_notes,
        "resale_impact": resale_impact
    }
