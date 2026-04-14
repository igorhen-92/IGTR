from typing import Dict, Any, List
from src.core.contracts import QualityPack

class QualidadePro:
    """
    IGTR Universal Library: QualidadePro.
    Role: Transforms Signal + Context into Expected Trade Quality.
    Governance: LOCKED (Wave 1.4 Approved)
    Version: 1.5.0
    """

    def __init__(self):
        self.version = "1.5.0"
        self.status = "LOCKED"

    def calculate_quality(self, signal_pack: Dict[str, Any], context_pack: Dict[str, Any]) -> Dict[str, Any]:
        """
        Consolidates Signal and Context into a Quality Pack (Blueprint 5.5).
        Enforced by Wave 1.5 Governance Contracts.
        """
        # Logic: Signal strength (0-1) weighted by Context alignment (0-1)
        s_score = signal_pack.get("qualidadeEstruturalEntrada", 0.7)
        c_aligment = context_pack.get("macroAlignment", 0.5)
        
        # 1. Quality Score: Main metric of expected edge
        q_score = round((s_score * 0.6) + (c_aligment * 0.4), 4)
        
        # 2. Continuation Score: Probability of movement developing
        momentum = context_pack.get("trend_slope", 0.0)
        continuation = round(0.5 + (momentum * 0.5), 4) # Normalized
        
        # 3. Fragility Score: Probability of failure / invalidation
        vol_class = context_pack.get("volatilityClass", "LOW")
        fragility = 0.3 if vol_class == "LOW" else 0.7
        
        result = {
            "qualityScore": q_score,
            "continuationScore": continuation,
            "fragilityScore": fragility,
            "executionScore": 0.2, # Standard
            "alignmentScore": c_aligment,
            "managementClass": "STANDARD" if fragility < 0.6 else "DEFENSIVE",
            "scenarioFitScore": round(q_score * (1 - fragility), 4),
            "edgeDecayExpected": 0.05 # Blueprint 5.5: Maintenance Pack
        }
        
        return QualityPack(**result).model_dump()

    def calculate_maintenance(self, current_quality: Dict[str, Any], bars_passed: int) -> Dict[str, Any]:
        """
        Calculates the decay of the edge over time (Blueprint 5.5).
        """
        decay = current_quality.get("edgeDecayExpected", 0.05) * bars_passed
        new_score = max(0, current_quality.get("qualityScore", 0) - decay)
        
        return {
            "currentQualityScore": round(new_score, 4),
            "isEdgeValid": new_score > 0.4,
            "maintenanceAction": "HOLD" if new_score > 0.6 else "EXIT_DETERIORATION"
        }
