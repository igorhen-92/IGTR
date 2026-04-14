from typing import Dict, Any, List
from src.core.contracts import DecisionPack

class AvaliacaoPro:
    """
    IGTR Universal Library: AvaliacaoPro.
    Role: Transforms Quality into Operational Decision.
    Governance: STABLE (Wave 1.4 Approved)
    Version: 1.5.0
    """
    
    def __init__(self, thresholds: Dict[str, float] = None):
        self.version = "1.5.0"
        self.status = "STABLE"
        self.thresholds = thresholds or {"min_quality": 0.65, "min_confidence": 0.70}

    def evaluate(self, quality_pack: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transforming quality into a go/no-go decision.
        Enforced by Wave 1.5 Governance Contracts.
        """
        q_score = quality_pack.get("qualityScore", 0)
        fragility = quality_pack.get("fragilityScore", 0.5)
        
        # Real Conflict Score Calculation: High Quality + High Fragility = High Conflict
        conflict = round(q_score * fragility, 4)
        
        # Real Confidence: Weighted balance between Quality and Stability (inverse of fragility)
        confidence = round(q_score * (1 - fragility), 4)
        
        allow = q_score >= self.thresholds["min_quality"] and fragility < 0.8 and conflict < 0.6
        
        result = {
            "allowTrade": allow,
            "tradeMode": "RUNNER" if q_score > 0.85 else "STANDARD",
            "qualityBand": "HIGH" if q_score > 0.8 else "MID",
            "decisionConfidence": confidence,
            "decisionConflictScore": conflict,
            "approvalMargin": round(q_score - self.thresholds["min_quality"], 4),
            "rejectReasonPack": [] if allow else ["QUALITY_BELOW_THRESHOLD" if q_score < self.thresholds["min_quality"] else "HIGH_CONFLICT"],
            "version": self.version
        }
        
        # Governance Enforcement: Validate Output Contract
        return DecisionPack(**result).model_dump()
