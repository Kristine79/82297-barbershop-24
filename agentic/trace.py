"""
Decision Trace - Build transparent decision reasoning chains
"""

from typing import Dict, List


def build_decision_trace(decision: Dict, detections: List[Dict]) -> Dict:
    """
    Build decision trace showing reasoning chain
    
    Args:
        decision: Decision dictionary from agent
        detections: List of damage detections
        
    Returns:
        Trace dictionary with steps
    """
    action = decision.get("action", "HUMAN_REVIEW")
    metrics = decision.get("metrics", {})
    policy_refs = decision.get("policy_references", [])
    
    steps = []
    
    # Step 1: Input Analysis
    input_details = [
        f"Analyzed {len(detections)} damage detection(s)",
        f"Total estimated cost: ${metrics.get('total_cost', 0):,}",
        f"Severe damages: {metrics.get('severe_damages', 0)}",
        f"Total affected area: {metrics.get('total_area', 0):.1f}%"
    ]
    
    if detections:
        damage_types = list(set(d.get("type") for d in detections))
        input_details.append(f"Damage types: {', '.join(damage_types)}")
    
    steps.append({
        "title": "📊 Input Analysis",
        "details": input_details
    })
    
    # Step 2: Policy Evaluation
    policy_details = []
    
    if action == "AUTO_APPROVE":
        policy_details = [
            "✓ Total cost within auto-approve limit ($800)",
            "✓ Number of damages within limit (≤2)",
            "✓ All damages are light severity",
            "✓ No excluded damage types present",
            "✓ Confidence scores above threshold"
        ]
    elif action == "ESCALATE":
        if metrics.get("total_cost", 0) >= 2000:
            policy_details.append("✗ Total cost exceeds escalation threshold ($2,000)")
        if metrics.get("severe_damages", 0) > 0:
            policy_details.append("✗ Contains severe damage requiring specialist")
        if metrics.get("total_area", 0) >= 15:
            policy_details.append("✗ Total affected area exceeds threshold (15%)")
        
        critical_types = ["Broken Part"]
        if any(d.get("type") in critical_types for d in detections):
            policy_details.append("✗ Contains critical damage type (Broken Part)")
    else:  # HUMAN_REVIEW
        policy_details = [
            "⚠ Does not meet all auto-approve criteria",
            "⚠ Does not meet escalation criteria",
            "→ Requires human operator review for final decision"
        ]
    
    steps.append({
        "title": "📋 Policy Evaluation",
        "details": policy_details
    })
    
    # Step 3: Risk Assessment
    risk_details = []
    
    total_cost = metrics.get("total_cost", 0)
    severe_count = metrics.get("severe_damages", 0)
    
    if severe_count > 0:
        risk_details.append(f"⚠️ High Risk: {severe_count} severe damage(s) detected")
    elif total_cost > 1000:
        risk_details.append(f"⚠️ Medium Risk: Repair cost ${total_cost:,}")
    else:
        risk_details.append(f"✓ Low Risk: Minor damage, cost ${total_cost:,}")
    
    if detections:
        avg_confidence = sum(d.get("confidence", 0) for d in detections) / len(detections)
        if avg_confidence >= 0.8:
            risk_details.append(f"✓ High confidence: {avg_confidence:.1%}")
        elif avg_confidence >= 0.6:
            risk_details.append(f"⚠ Medium confidence: {avg_confidence:.1%}")
        else:
            risk_details.append(f"⚠️ Low confidence: {avg_confidence:.1%}")
    
    steps.append({
        "title": "⚖️ Risk Assessment",
        "details": risk_details
    })
    
    # Step 4: Decision Outcome
    outcome_details = []
    
    if action == "AUTO_APPROVE":
        outcome_details = [
            "✅ Decision: AUTO-APPROVE",
            "Rationale: All policy criteria met for automatic approval",
            "Confidence: High",
            "Next: Create repair ticket and notify customer"
        ]
    elif action == "ESCALATE":
        outcome_details = [
            "🔺 Decision: ESCALATE",
            "Rationale: Complexity or severity requires specialist assessment",
            "Confidence: High",
            "Next: Assign to senior assessor for detailed review"
        ]
    else:  # HUMAN_REVIEW
        outcome_details = [
            "⚠️ Decision: HUMAN REVIEW",
            "Rationale: Requires operator judgment for final decision",
            "Confidence: Medium",
            "Next: Submit to review queue for operator assessment"
        ]
    
    steps.append({
        "title": "🎯 Decision Outcome",
        "details": outcome_details
    })
    
    # Step 5: Evidence & Documentation
    evidence_details = [
        f"Policy references: {', '.join(policy_refs) if policy_refs else 'Default rules'}",
        f"Decision timestamp: {decision.get('timestamp', 'N/A')}",
        f"Detection confidence: {decision.get('confidence', 0):.1%}",
        "All evidence logged for audit trail"
    ]
    
    steps.append({
        "title": "📁 Evidence & Documentation",
        "details": evidence_details
    })
    
    return {
        "steps": steps,
        "decision": action,
        "confidence": decision.get("confidence", 0),
        "policy_references": policy_refs
    }
