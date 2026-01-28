"""
Policy-driven decision agent for damage assessment
"""
import yaml
from typing import Dict, List, Optional
from pathlib import Path


class DecisionAgent:
    """
    Rule-based decision agent that evaluates damage signals against policies
    """
    
    DECISION_TYPES = ["AUTO_APPROVE", "HUMAN_REVIEW", "ESCALATE"]
    
    def __init__(self, policy_path: Optional[str] = None):
        """
        Initialize decision agent with policies
        
        Args:
            policy_path: Path to YAML policy file
        """
        self.policies = self._load_policies(policy_path)
        self.retriever = KnowledgeRetriever()
    
    def evaluate(self, damage_signal: Dict) -> Dict:
        """
        Evaluate damage signal and make decision
        
        Args:
            damage_signal: Normalized damage signal
            
        Returns:
            Decision dictionary with outcome and reasoning
        """
        # Extract signal components
        damage_type = damage_signal.get("damage_type", "Unknown")
        severity = damage_signal.get("severity", "Unknown")
        confidence = damage_signal.get("confidence", 0.0)
        estimated_cost = damage_signal.get("estimated_cost", 0)
        area_percentage = damage_signal.get("area_percentage", 0.0)
        
        # Decision logic based on policies
        decision = self._apply_decision_rules(
            damage_type, severity, confidence, estimated_cost, area_percentage
        )
        
        # Retrieve relevant knowledge
        query = f"{damage_type} {severity} damage assessment"
        kb_chunks = self.retriever.retrieve(query, top_k=3)
        
        # Build reasoning
        reasoning = self._build_reasoning(
            decision, damage_type, severity, confidence, estimated_cost, kb_chunks
        )
        
        return {
            "decision": decision,
            "reasoning": reasoning,
            "confidence": confidence,
            "policy_refs": self._get_policy_refs(decision),
            "kb_insights": kb_chunks
        }
    
    def _apply_decision_rules(self, damage_type: str, severity: str, 
                             confidence: float, cost: int, area: float) -> str:
        """Apply rule-based decision logic"""
        
        # Rule 1: Low confidence always requires human review
        if confidence < 0.7:
            return "HUMAN_REVIEW"
        
        # Rule 2: Severe damage or high cost escalates
        if severity == "Severe" or cost > 1500:
            return "ESCALATE"
        
        # Rule 3: Broken parts always escalate
        if damage_type == "Broken Part":
            return "ESCALATE"
        
        # Rule 4: Light damage with high confidence auto-approves
        if severity == "Light" and confidence >= 0.85 and cost < 500:
            return "AUTO_APPROVE"
        
        # Rule 5: Moderate damage requires human review
        if severity == "Moderate":
            return "HUMAN_REVIEW"
        
        # Default: Human review for safety
        return "HUMAN_REVIEW"
    
    def _build_reasoning(self, decision: str, damage_type: str, severity: str,
                        confidence: float, cost: int, kb_chunks: List[Dict]) -> List[str]:
        """Build human-readable reasoning steps"""
        reasoning = []
        
        # Detection summary
        reasoning.append(f"Detected {severity.lower()} {damage_type.lower()} with {confidence:.1%} confidence")
        
        # Cost consideration
        reasoning.append(f"Estimated repair cost: ${cost:,}")
        
        # Decision explanation
        if decision == "AUTO_APPROVE":
            reasoning.append("Low-risk case meeting auto-approval criteria")
            reasoning.append("Standard repair procedures apply")
        elif decision == "HUMAN_REVIEW":
            reasoning.append("Moderate complexity requiring operator assessment")
            reasoning.append("Human judgment needed for accurate evaluation")
        else:  # ESCALATE
            reasoning.append("High-risk or complex case requiring senior review")
            reasoning.append("Additional documentation and approval needed")
        
        # Add KB insights if available
        if kb_chunks:
            reasoning.append(f"Relevant guidance found in knowledge base")
        
        return reasoning
    
    def _get_policy_refs(self, decision: str) -> List[str]:
        """Get policy references for decision"""
        refs = {
            "AUTO_APPROVE": ["POL-001: Auto-Approval Criteria", "SOP-101: Standard Repair"],
            "HUMAN_REVIEW": ["POL-002: Human Review Requirements", "SOP-102: Assessment Protocol"],
            "ESCALATE": ["POL-003: Escalation Triggers", "SOP-103: Senior Review Process"]
        }
        return refs.get(decision, [])
    
    def _load_policies(self, policy_path: Optional[str]) -> Dict:
        """Load policies from YAML file"""
        if policy_path and Path(policy_path).exists():
            with open(policy_path, 'r') as f:
                return yaml.safe_load(f)
        
        # Default policies
        return {
            "auto_approve": {
                "max_cost": 500,
                "min_confidence": 0.85,
                "allowed_severities": ["Light"]
            },
            "escalate": {
                "min_cost": 1500,
                "trigger_severities": ["Severe"],
                "trigger_types": ["Broken Part"]
            }
        }


class KnowledgeRetriever:
    """
    Simple knowledge base retriever for SOPs and guidance
    """
    
    def __init__(self, kb_path: Optional[str] = None):
        """Initialize knowledge retriever"""
        self.kb_path = kb_path
        self.knowledge_base = self._load_knowledge_base()
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve relevant knowledge chunks
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of knowledge chunks with scores
        """
        # Simple keyword matching (in production, use embeddings)
        results = []
        query_lower = query.lower()
        
        for chunk in self.knowledge_base:
            # Calculate simple relevance score
            score = sum(1 for word in query_lower.split() if word in chunk["content"].lower())
            if score > 0:
                results.append({
                    "content": chunk["content"],
                    "source": chunk["source"],
                    "score": score
                })
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    def _load_knowledge_base(self) -> List[Dict]:
        """Load knowledge base from files"""
        # Default knowledge base
        return [
            {
                "content": "Light scratches can typically be buffed out with standard polishing compounds. Cost range: $100-$300.",
                "source": "SOP-101: Standard Repair Procedures"
            },
            {
                "content": "Moderate dents require paintless dent repair (PDR) or body filler. Assess paint integrity first.",
                "source": "SOP-102: Dent Assessment Protocol"
            },
            {
                "content": "Severe damage affecting structural components must be escalated to senior assessors immediately.",
                "source": "POL-003: Escalation Policy"
            },
            {
                "content": "Broken parts require OEM or aftermarket replacement. Verify part availability before approval.",
                "source": "SOP-104: Parts Replacement Guide"
            },
            {
                "content": "Paint damage assessment: Check for rust, primer exposure, and clear coat integrity.",
                "source": "SOP-105: Paint Damage Evaluation"
            },
            {
                "content": "Auto-approval limited to cosmetic damage under $500 with 85%+ confidence.",
                "source": "POL-001: Auto-Approval Criteria"
            }
        ]
