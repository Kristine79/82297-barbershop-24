"""
Explanation generation for decisions and insights
"""
from typing import Dict, List


def build_customer_explanation(decision: Dict, damage_signal: Dict) -> str:
    """
    Build customer-friendly explanation of the decision
    
    Args:
        decision: Decision dictionary from agent
        damage_signal: Damage signal data
        
    Returns:
        Customer-friendly explanation text
    """
    damage_type = damage_signal.get("damage_type", "Unknown")
    severity = damage_signal.get("severity", "Unknown")
    cost = damage_signal.get("estimated_cost", 0)
    decision_type = decision.get("decision", "UNKNOWN")
    
    explanations = {
        "AUTO_APPROVE": f"""
✅ **Good News!** Your claim has been automatically approved.

We've assessed the {severity.lower()} {damage_type.lower()} on your vehicle. Based on our analysis, 
this is a straightforward repair case that meets our auto-approval criteria.

**Estimated Repair Cost:** ${cost:,}

**Next Steps:**
- A repair ticket has been created
- You'll receive confirmation via email shortly
- Schedule your repair at any approved facility
- No additional documentation needed

Your claim will be processed within 24 hours.
        """,
        
        "HUMAN_REVIEW": f"""
🔍 **Review Required**

We've detected {severity.lower()} {damage_type.lower()} on your vehicle. To ensure accurate 
assessment and the best outcome for you, this case requires review by one of our specialists.

**Estimated Repair Cost:** ${cost:,}

**What This Means:**
- A claims specialist will review your case within 24-48 hours
- You may be contacted for additional photos or information
- This ensures you receive the most accurate assessment
- No action needed from you at this time

We appreciate your patience as we ensure your claim is handled properly.
        """,
        
        "ESCALATE": f"""
⚠️ **Senior Review Required**

We've identified {severity.lower()} {damage_type.lower()} that requires specialized assessment. 
Your case has been escalated to our senior claims team for thorough evaluation.

**Estimated Repair Cost:** ${cost:,}+

**What Happens Next:**
- A senior assessor will review your case within 48 hours
- You may be asked to provide additional documentation
- We may schedule an in-person inspection
- We're committed to ensuring comprehensive coverage

Your case is important to us, and we want to ensure it receives the attention it deserves.
        """
    }
    
    return explanations.get(decision_type, "Your claim is being processed.")


def format_kb_insights(kb_chunks: List[Dict], max_items: int = 4) -> List[Dict]:
    """
    Format knowledge base insights for display
    
    Args:
        kb_chunks: List of KB chunks with scores
        max_items: Maximum number of insights to return
        
    Returns:
        Formatted insights list
    """
    insights = []
    
    for chunk in kb_chunks[:max_items]:
        insights.append({
            "content": chunk["content"],
            "source": chunk["source"],
            "relevance": chunk.get("score", 0)
        })
    
    return insights


def build_expert_insight(damage_signal: Dict) -> str:
    """
    Build expert-level technical insight
    
    Args:
        damage_signal: Damage signal data
        
    Returns:
        Expert insight text
    """
    damage_type = damage_signal.get("damage_type", "Unknown")
    severity = damage_signal.get("severity", "Unknown")
    area = damage_signal.get("area_percentage", 0)
    location = damage_signal.get("location", "unknown")
    
    insights = {
        "Scratch": f"""
**Technical Assessment:**
- Surface-level damage affecting paint layers
- Location: {location}
- Affected area: {area:.1f}% of visible surface
- Repair method: Buffing/polishing for light, repainting for moderate/severe
- Typical turnaround: 1-3 days depending on severity
        """,
        
        "Dent": f"""
**Technical Assessment:**
- Body panel deformation without paint damage
- Location: {location}
- Affected area: {area:.1f}% of panel
- Repair method: PDR (Paintless Dent Repair) if paint intact, otherwise body filler
- Typical turnaround: 2-5 days depending on accessibility
        """,
        
        "Broken Part": f"""
**Technical Assessment:**
- Component failure requiring replacement
- Location: {location}
- Affected area: {area:.1f}%
- Repair method: OEM or aftermarket part replacement
- Typical turnaround: 3-7 days (depends on part availability)
- May require additional structural inspection
        """,
        
        "Paint Damage": f"""
**Technical Assessment:**
- Paint system compromise (clear coat, base coat, or primer)
- Location: {location}
- Affected area: {area:.1f}% of surface
- Repair method: Spot repair or panel repaint
- Typical turnaround: 2-4 days including cure time
- Check for rust or corrosion underneath
        """
    }
    
    return insights.get(damage_type, "Technical assessment pending.")


def build_decision_summary(decision: Dict, damage_signal: Dict) -> Dict:
    """
    Build comprehensive decision summary
    
    Args:
        decision: Decision dictionary
        damage_signal: Damage signal data
        
    Returns:
        Summary dictionary
    """
    return {
        "outcome": decision.get("decision", "UNKNOWN"),
        "confidence": decision.get("confidence", 0.0),
        "damage_type": damage_signal.get("damage_type", "Unknown"),
        "severity": damage_signal.get("severity", "Unknown"),
        "estimated_cost": damage_signal.get("estimated_cost", 0),
        "reasoning_steps": decision.get("reasoning", []),
        "policy_references": decision.get("policy_refs", []),
        "next_actions": _get_next_actions(decision.get("decision", "UNKNOWN"))
    }


def _get_next_actions(decision_type: str) -> List[str]:
    """Get recommended next actions for decision type"""
    actions = {
        "AUTO_APPROVE": [
            "Create repair ticket",
            "Send customer notification",
            "Schedule repair appointment",
            "Process payment authorization"
        ],
        "HUMAN_REVIEW": [
            "Assign to claims specialist",
            "Request additional documentation if needed",
            "Schedule follow-up within 24-48 hours",
            "Update customer on status"
        ],
        "ESCALATE": [
            "Assign to senior assessor",
            "Request comprehensive documentation",
            "Schedule in-person inspection if needed",
            "Prepare escalation packet"
        ]
    }
    return actions.get(decision_type, ["Process claim"])
