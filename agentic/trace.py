"""
Decision trace builder for transparency and auditability
"""
from typing import Dict, List


def build_decision_trace(primary_detection: Dict, signal: Dict, decision: Dict) -> Dict:
    """
    Build complete decision trace showing reasoning chain
    
    Args:
        primary_detection: Primary damage detection
        signal: Normalized damage signal
        decision: Decision output from agent
        
    Returns:
        Decision trace with steps
    """
    steps = []
    
    # Step 1: Detection
    steps.append({
        "title": "🔍 Damage Detection",
        "details": [
            f"Type: {signal.get('damage_type', 'Unknown')}",
            f"Severity: {signal.get('severity', 'Unknown')}",
            f"Confidence: {signal.get('confidence', 0):.1%}",
            f"Location: {signal.get('location', 'unknown')}",
            f"Affected Area: {signal.get('area_percentage', 0):.1f}%"
        ]
    })
    
    # Step 2: Signal Normalization
    steps.append({
        "title": "📊 Signal Analysis",
        "details": [
            f"Estimated Cost: ${signal.get('estimated_cost', 0):,}",
            f"Risk Assessment: {_assess_risk(signal)}",
            f"Complexity Level: {_assess_complexity(signal)}",
            f"Urgency: {_assess_urgency(signal)}"
        ]
    })
    
    # Step 3: Policy Evaluation
    steps.append({
        "title": "📋 Policy Evaluation",
        "details": decision.get("reasoning", ["Evaluating against policies..."])
    })
    
    # Step 4: Decision Output
    decision_type = decision.get("decision", "UNKNOWN")
    decision_emoji = {"AUTO_APPROVE": "✅", "HUMAN_REVIEW": "🔍", "ESCALATE": "⚠️"}
    
    steps.append({
        "title": f"{decision_emoji.get(decision_type, '❓')} Decision: {decision_type}",
        "details": [
            f"Outcome: {decision_type.replace('_', ' ').title()}",
            f"Confidence: {decision.get('confidence', 0):.1%}",
            "Policy References:",
            *[f"  • {ref}" for ref in decision.get("policy_refs", [])]
        ]
    })
    
    # Step 5: Knowledge Base Insights
    kb_insights = decision.get("kb_insights", [])
    if kb_insights:
        steps.append({
            "title": "💡 Knowledge Base Insights",
            "details": [
                f"Retrieved {len(kb_insights)} relevant guidance documents:",
                *[f"  • {chunk['source']}" for chunk in kb_insights[:3]]
            ]
        })
    
    return {
        "steps": steps,
        "total_steps": len(steps),
        "decision": decision_type,
        "traceable": True
    }


def _assess_risk(signal: Dict) -> str:
    """Assess risk level from signal"""
    severity = signal.get("severity", "Unknown")
    cost = signal.get("estimated_cost", 0)
    
    if severity == "Severe" or cost > 1500:
        return "High"
    elif severity == "Moderate" or cost > 500:
        return "Medium"
    else:
        return "Low"


def _assess_complexity(signal: Dict) -> str:
    """Assess repair complexity"""
    damage_type = signal.get("damage_type", "Unknown")
    severity = signal.get("severity", "Unknown")
    
    if damage_type == "Broken Part" or severity == "Severe":
        return "High"
    elif severity == "Moderate":
        return "Medium"
    else:
        return "Low"


def _assess_urgency(signal: Dict) -> str:
    """Assess repair urgency"""
    severity = signal.get("severity", "Unknown")
    damage_type = signal.get("damage_type", "Unknown")
    
    if damage_type == "Broken Part" and severity == "Severe":
        return "Critical"
    elif severity == "Severe":
        return "High"
    elif severity == "Moderate":
        return "Medium"
    else:
        return "Low"


def format_trace_for_display(trace: Dict) -> str:
    """
    Format trace for human-readable display
    
    Args:
        trace: Decision trace dictionary
        
    Returns:
        Formatted string
    """
    output = []
    output.append("=" * 60)
    output.append("DECISION TRACE")
    output.append("=" * 60)
    output.append("")
    
    for i, step in enumerate(trace["steps"], 1):
        output.append(f"Step {i}: {step['title']}")
        output.append("-" * 60)
        for detail in step["details"]:
            output.append(f"  {detail}")
        output.append("")
    
    output.append("=" * 60)
    output.append(f"Final Decision: {trace['decision']}")
    output.append(f"Traceable: {trace['traceable']}")
    output.append("=" * 60)
    
    return "\n".join(output)
