"""
Decision Agent - Policy-driven decision making for car damage assessment
Implements AUTO_APPROVE, HUMAN_REVIEW, and ESCALATE decision paths
"""

import yaml
import os
from typing import Dict, List, Optional
from datetime import datetime


class DecisionAgent:
    """
    Policy-driven decision agent for car damage assessment
    Makes transparent, auditable decisions based on explicit rules
    """
    
    DECISION_ACTIONS = {
        "AUTO_APPROVE": "✅ Auto-Approve",
        "HUMAN_REVIEW": "⚠️ Human Review Required",
        "ESCALATE": "🔺 Escalate to Specialist"
    }
    
    def __init__(self, policies_dir: str = "policies"):
        """
        Initialize decision agent with policies
        
        Args:
            policies_dir: Directory containing policy YAML files
        """
        self.policies_dir = policies_dir
        self.policies = self._load_policies()
        self.retriever = SimpleKnowledgeRetriever()
    
    def _load_policies(self) -> Dict:
        """Load policies from YAML files"""
        default_policies = {
            "auto_approve": {
                "max_total_cost": 800,
                "max_damages": 2,
                "allowed_severities": ["Light"],
                "excluded_types": ["Broken Part"]
            },
            "escalate": {
                "min_total_cost": 2000,
                "min_severe_damages": 1,
                "critical_types": ["Broken Part"],
                "max_area_percentage": 15
            },
            "confidence_threshold": 0.6
        }
        
        # Try to load from file
        policy_file = os.path.join(self.policies_dir, "assessment_policy.yaml")
        if os.path.exists(policy_file):
            try:
                with open(policy_file, 'r') as f:
                    loaded = yaml.safe_load(f)
                    if loaded:
                        return loaded
            except Exception as e:
                print(f"Error loading policies: {e}. Using defaults.")
        
        return default_policies
    
    def decide(self, detections: List[Dict], image_info: Dict = None) -> Dict:
        """
        Make decision based on detections and policies
        
        Args:
            detections: List of damage detections
            image_info: Optional image metadata
            
        Returns:
            Decision dictionary with action, reason, and metadata
        """
        if not detections:
            return {
                "action": "AUTO_APPROVE",
                "reason": "No damage detected",
                "confidence": 1.0,
                "policy_references": [],
                "timestamp": datetime.now().isoformat()
            }
        
        # Calculate metrics
        total_cost = sum(d.get("estimated_cost", 0) for d in detections)
        total_damages = len(detections)
        severe_damages = sum(1 for d in detections if d.get("severity") == "Severe")
        total_area = sum(d.get("area_percentage", 0) for d in detections)
        avg_confidence = sum(d.get("confidence", 0) for d in detections) / len(detections)
        
        damage_types = [d.get("type") for d in detections]
        severities = [d.get("severity") for d in detections]
        
        # Check for escalation conditions
        escalate_policy = self.policies.get("escalate", {})
        
        if total_cost >= escalate_policy.get("min_total_cost", 2000):
            return {
                "action": "ESCALATE",
                "reason": f"Total repair cost (${total_cost}) exceeds escalation threshold (${escalate_policy.get('min_total_cost', 2000)})",
                "confidence": avg_confidence,
                "policy_references": ["escalate.min_total_cost"],
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_cost": total_cost,
                    "total_damages": total_damages,
                    "severe_damages": severe_damages,
                    "total_area": total_area
                }
            }
        
        if severe_damages >= escalate_policy.get("min_severe_damages", 1):
            return {
                "action": "ESCALATE",
                "reason": f"Contains {severe_damages} severe damage(s) requiring specialist assessment",
                "confidence": avg_confidence,
                "policy_references": ["escalate.min_severe_damages"],
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_cost": total_cost,
                    "total_damages": total_damages,
                    "severe_damages": severe_damages,
                    "total_area": total_area
                }
            }
        
        critical_types = escalate_policy.get("critical_types", ["Broken Part"])
        if any(dtype in critical_types for dtype in damage_types):
            return {
                "action": "ESCALATE",
                "reason": f"Contains critical damage type requiring specialist assessment",
                "confidence": avg_confidence,
                "policy_references": ["escalate.critical_types"],
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_cost": total_cost,
                    "total_damages": total_damages,
                    "severe_damages": severe_damages,
                    "total_area": total_area
                }
            }
        
        if total_area >= escalate_policy.get("max_area_percentage", 15):
            return {
                "action": "ESCALATE",
                "reason": f"Total affected area ({total_area:.1f}%) exceeds threshold",
                "confidence": avg_confidence,
                "policy_references": ["escalate.max_area_percentage"],
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_cost": total_cost,
                    "total_damages": total_damages,
                    "severe_damages": severe_damages,
                    "total_area": total_area
                }
            }
        
        # Check for auto-approve conditions
        auto_approve_policy = self.policies.get("auto_approve", {})
        
        can_auto_approve = True
        reasons = []
        
        if total_cost > auto_approve_policy.get("max_total_cost", 800):
            can_auto_approve = False
            reasons.append(f"Cost ${total_cost} exceeds auto-approve limit")
        
        if total_damages > auto_approve_policy.get("max_damages", 2):
            can_auto_approve = False
            reasons.append(f"{total_damages} damages exceed limit")
        
        allowed_severities = auto_approve_policy.get("allowed_severities", ["Light"])
        if not all(s in allowed_severities for s in severities):
            can_auto_approve = False
            reasons.append("Contains non-light severity damage")
        
        excluded_types = auto_approve_policy.get("excluded_types", ["Broken Part"])
        if any(dtype in excluded_types for dtype in damage_types):
            can_auto_approve = False
            reasons.append("Contains excluded damage type")
        
        confidence_threshold = self.policies.get("confidence_threshold", 0.6)
        if avg_confidence < confidence_threshold:
            can_auto_approve = False
            reasons.append(f"Average confidence {avg_confidence:.2f} below threshold")
        
        if can_auto_approve:
            return {
                "action": "AUTO_APPROVE",
                "reason": "All criteria met for automatic approval: low cost, minor damage, high confidence",
                "confidence": avg_confidence,
                "policy_references": ["auto_approve.max_total_cost", "auto_approve.max_damages", "auto_approve.allowed_severities"],
                "timestamp": datetime.now().isoformat(),
                "metrics": {
                    "total_cost": total_cost,
                    "total_damages": total_damages,
                    "severe_damages": severe_damages,
                    "total_area": total_area
                }
            }
        
        # Default to human review
        return {
            "action": "HUMAN_REVIEW",
            "reason": "Requires operator review: " + "; ".join(reasons),
            "confidence": avg_confidence,
            "policy_references": ["human_review.default"],
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "total_cost": total_cost,
                "total_damages": total_damages,
                "severe_damages": severe_damages,
                "total_area": total_area
            }
        }
    
    def get_action_items(self, decision: Dict) -> List[str]:
        """
        Get action items based on decision
        
        Args:
            decision: Decision dictionary
            
        Returns:
            List of action items
        """
        action = decision.get("action", "HUMAN_REVIEW")
        
        if action == "AUTO_APPROVE":
            return [
                "Create repair ticket in system",
                "Notify customer of approval",
                "Schedule repair appointment",
                "Generate cost estimate document"
            ]
        elif action == "HUMAN_REVIEW":
            return [
                "Verify VIN and policy details",
                "Confirm damage severity assessment",
                "Request additional photos if needed",
                "Evaluate repair vs replacement options",
                "Make final approval decision"
            ]
        else:  # ESCALATE
            return [
                "Assign to senior damage assessor",
                "Request comprehensive documentation",
                "Schedule in-person inspection if needed",
                "Generate escalation packet with all evidence",
                "Notify customer of extended review timeline"
            ]
    
    def get_policy_info(self) -> Dict:
        """Get current policy configuration"""
        return self.policies


class SimpleKnowledgeRetriever:
    """Simple knowledge base retriever for guidance"""
    
    def __init__(self):
        self.knowledge_base = {
            "scratch": {
                "description": "Surface-level damage to paint or clear coat",
                "repair_methods": ["Touch-up paint", "Buffing", "Repainting"],
                "typical_cost": "$100-$800",
                "urgency": "Low to Medium"
            },
            "dent": {
                "description": "Deformation of metal body panels",
                "repair_methods": ["Paintless dent repair", "Body filler", "Panel replacement"],
                "typical_cost": "$200-$1200",
                "urgency": "Medium"
            },
            "broken_part": {
                "description": "Structural or functional component damage",
                "repair_methods": ["Part replacement", "Structural repair"],
                "typical_cost": "$300-$2000+",
                "urgency": "High"
            },
            "paint_damage": {
                "description": "Paint chipping, peeling, or discoloration",
                "repair_methods": ["Spot painting", "Panel repainting", "Full respray"],
                "typical_cost": "$150-$900",
                "urgency": "Medium"
            }
        }
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant knowledge
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of knowledge items with scores
        """
        query_lower = query.lower()
        results = []
        
        for key, value in self.knowledge_base.items():
            if key in query_lower or any(word in query_lower for word in key.split('_')):
                results.append({
                    "content": value,
                    "source": f"knowledge_base/{key}",
                    "score": 0.9,
                    "title": key.replace('_', ' ').title()
                })
        
        return results[:top_k]
