from typing import Dict, Any
from src.core.contracts_v2 import AvaliacaoProOutput, SystemMetadata

class AvaliacaoPro:
    """
    IGTR Universal Library: AvaliacaoPro.
    Role: Transforms Quality into Operational Decision.
    Governance: STABLE (Wave 1.4 Approved)
    Version: 1.5.0
    """
    
    def __init__(self, metadata: SystemMetadata, thresholds: Dict[str, float] = None):
        self.metadata = metadata
        self.version = "1.5.0"
        self.status = "STABLE"
        self.thresholds = thresholds or {"min_quality": 0.65, "min_confidence": 0.70}

    def execute(self, quality_pack: Dict[str, Any], context_pack: Dict[str, Any]) -> Dict[str, Any]:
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
        
        output = {
            "metadata": self.metadata,
            "allowTrade": allow,
            "tradeMode": "RUNNER" if q_score > 0.85 else "STANDARD",
            "qualityBand": "HIGH" if q_score > 0.8 else "MID",
            "runnerEligible": q_score > 0.80 and fragility < 0.4,
            "riskIntent": 1.0 if allow else 0.0,
            "decisionConfidence": confidence,
            "decisionConflictScore": conflict,
            "approvalMargin": round(q_score - self.thresholds["min_quality"], 4),
            "evaluationReasonPrimary": "QUALITY_OK" if allow else "QUALITY_BELOW_THRESHOLD" if q_score < self.thresholds["min_quality"] else "HIGH_CONFLICT",
            "evaluationReasonSecondary": "FRAGILITY_OK" if fragility < 0.6 else "REDUCED_SIZE_FRAGILE"
        }
        
        # Governance Enforcement: Validate Output Contract
        return AvaliacaoProOutput(**output).model_dump()
