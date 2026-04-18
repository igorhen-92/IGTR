from typing import Dict, Any
from src.core.contracts_v2 import QualidadeProOutput, SystemMetadata

class QualidadePro:
    """
    IGTR Universal Library: QualidadePro.
    Role: Transforms Signal + Context into Expected Trade Quality.
    Governance: LOCKED (Wave 1.4 Approved)
    Version: 1.5.0
    """

    def __init__(self, metadata: SystemMetadata):
        self.metadata = metadata
        self.version = "1.5.0"
        self.status = "LOCKED"

    def execute(self, signal_pack: Dict[str, Any], context_pack: Dict[str, Any]) -> Dict[str, Any]:
        """
        Consolidates Signal and Context into a Quality Pack (Blueprint 5.5).
        Enforced by Wave 1.5 Governance Contracts.
        """
        # Logic: Signal strength (0-1) weighted by Context alignment (0-1)
        s_score = signal_pack.get("qualidadeEstruturalEntrada", 0.7)
        c_aligment = context_pack.get("mtfAlignment", 0.5)
        
        # 1. Quality Score: Main metric of expected edge
        q_score = round((s_score * 0.6) + (c_aligment * 0.4), 4)
        
        # 2. Continuation Score: Probability of movement developing
        momentum_label = context_pack.get("momentumState", "NORMAL")
        momentum_map = {"STRONG": 0.9, "NORMAL": 0.5, "WEAK": 0.2}
        momentum = momentum_map.get(momentum_label, 0.5)
        continuation = round(momentum, 4)
        
        # 3. Fragility Score: Probability of failure / invalidation
        fragility_label = context_pack.get("fragilityState", "STABLE")
        fragility = 0.3 if fragility_label == "STABLE" else 0.7
        
        output = {
            "metadata": self.metadata,
            "qualityScore": q_score,
            "continuationScore": continuation,
            "fragilityScore": fragility,
            "executionScore": context_pack.get("executionDifficulty", 0.5),
            "alignmentScore": c_aligment,
            "managementClass": "STANDARD" if fragility < 0.6 else "DEFENSIVE",
            "maintenanceDeltaScore": 0.05,
            "scenarioFitScore": round(q_score * (1 - fragility), 4),
            "entryContextConsistency": 1.0 if s_score > 0.6 and c_aligment > 0.5 else 0.4,
            "edgeDecayScore": 0.05
        }
        
        return QualidadeProOutput(**output).model_dump()

    def calculate_maintenance(self, current_quality: Dict[str, Any], bars_passed: int) -> Dict[str, Any]:
        """
        Calculates the decay of the edge over time (Blueprint 5.5).
        """
        decay = current_quality.get("edgeDecayScore", 0.05) * bars_passed
        new_score = max(0, current_quality.get("qualityScore", 0) - decay)
        
        return {
            "currentQualityScore": round(new_score, 4),
            "isEdgeValid": new_score > 0.4,
            "maintenanceAction": "HOLD" if new_score > 0.6 else "EXIT_DETERIORATION"
        }
