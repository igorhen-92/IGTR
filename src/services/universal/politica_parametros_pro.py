from typing import Dict, Any
from pydantic import BaseModel

class ParamPack(BaseModel):
    stopAtrMultEfetivo: float
    tp1REfetivo: float
    tp2REfetivo: float
    beAfterTp1Efetivo: bool
    trailAtrMultEfetivo: float
    runnerPolicy: str
    protectionUrgency: str
    parameterConfidence: float

class PoliticaParametrosPro:
    """
    IGTR Universal Library: PoliticaParametrosPro.
    Role: Structure the Trade Operationally (Stops, Targets, Trail).
    Blueprint: 5.8
    Governance: Wave 2.0+
    """

    def __init__(self):
        self.version = "1.0.0"
        self.status = "LOCKED"

    def get_effective_parameters(self, 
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
        tp1_r = 1.0  # 1:1 RR for TP1
        tp2_r = 2.0  # 2:1 RR for TP2
        trail_mult = 1.5
        
        # 2. Adaptation based on Context (Blueprint 5.8)
        if regime == "TREND":
            tp2_r = 3.0  # Allow further expansion in trends
            trail_mult = 1.2 # Tighter trail to lock profits
        elif regime == "CHOP":
            tp1_r = 0.8  # Quicker TP1
            stop_mult = 1.5 # Smaller stop in chop
            
        # 3. Adaptation based on Quality/Fragility
        if fragility > 0.7:
            protection_urgency = "HIGH (Fragile Market)"
            be_after_tp1 = True
        else:
            protection_urgency = "NORMAL"
            be_after_tp1 = False
            
        result = {
            "stopAtrMultEfetivo": stop_mult,
            "tp1REfetivo": tp1_r,
            "tp2REfetivo": tp2_r,
            "beAfterTp1Efetivo": be_after_tp1,
            "trailAtrMultEfetivo": trail_mult,
            "runnerPolicy": "ALLOW_RUNNER" if q_score > 0.8 else "NO_RUNNER",
            "protectionUrgency": protection_urgency,
            "parameterConfidence": round(q_score * 0.9, 2)
        }
        
        return ParamPack(**result).model_dump()
