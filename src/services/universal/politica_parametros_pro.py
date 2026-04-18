from typing import Dict, Any
from src.core.contracts_v2 import PoliticaParametrosProOutput, SystemMetadata

class PoliticaParametrosPro:
    """
    IGTR Universal Library: PoliticaParametrosPro.
    Role: Structure the Trade Operationally (Stops, Targets, Trail).
    Blueprint: 5.8
    Governance: Wave 2.0+
    """

    def __init__(self, metadata: SystemMetadata):
        self.metadata = metadata
        self.version = "1.0.0"
        self.status = "LOCKED"

    def execute(self, 
                quality_pack: Dict[str, Any], 
                context_pack: Dict[str, Any],
                risk_intent: str) -> Dict[str, Any]:
        """
        Adapts trade parameters based on quality, context and risk intent.
        """
        q_score = quality_pack.get("qualityScore", 0.5)
        regime = context_pack.get("localRegime", "NEUTRAL")
        fragility = quality_pack.get("fragilityScore", 0.5)
        
        # 1. Base Parameters (Institutional Standard)
        stop_mult = 2.0
        tp1_r = 1.0
        tp2_r = 2.0
        trail_mult = 1.5
        
        # 2. Adaptation based on Context (Blueprint 5.8)
        if regime == "TREND":
            tp2_r = 3.0
            trail_mult = 1.2
        elif regime == "CHOP":
            tp1_r = 0.8
            stop_mult = 1.5
            
        # 3. Adaptation based on Quality/Fragility
        protection_urgency = "NORMAL"
        be_after_tp1 = False
        if fragility > 0.7:
            protection_urgency = "HIGH (Fragile Market)"
            be_after_tp1 = True
            
        output = {
            "metadata": self.metadata,
            "stopAtrMultEfetivo": stop_mult,
            "tp1REfetivo": tp1_r,
            "tp2REfetivo": tp2_r,
            "tp1PctEfetivo": 0.5, # 50% exit at TP1
            "beAfterTp1Efetivo": be_after_tp1,
            "beBufferEfetivo": 0.1,
            "trailAtrMultEfetivo": trail_mult,
            "runnerPolicy": "ALLOW_RUNNER" if q_score > 0.8 else "NO_RUNNER",
            "protectionUrgency": protection_urgency
        }
        
        return PoliticaParametrosProOutput(**output).model_dump()
