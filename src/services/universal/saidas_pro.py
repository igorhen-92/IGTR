from typing import Dict, Any
from src.core.contracts_v2 import SaidasProOutput, SystemMetadata

class SaidasPro:
    """
    IGTR Universal Library: SaidasPro.
    Role: Semantic reasoning for position exiting.
    Faz: TP, SL, BE, Trail, TS, Exit Reason.
    Nao Faz: State management, Execution, Sizing.
    """

    def __init__(self, metadata: SystemMetadata):
        self.metadata = metadata

    def execute(self, position_data: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes price action against targets.
        """
        current_price = market_data.get("price", 0.0)
        tp = position_data.get("targetAtual", 0.0)
        sl = position_data.get("stopAtual", 0.0)
        
        reason = "KEEP"
        event = "NONE"
        urgency = "LOW"
        
        if current_price >= tp and tp > 0:
            reason = "TAKE_PROFIT"
            event = "EXIT_TP"
            urgency = "HIGH"
        elif current_price <= sl and sl > 0:
            reason = "STOP_LOSS"
            event = "EXIT_SL"
            urgency = "CRITICAL"
            
        output = {
            "metadata": self.metadata,
            "exitPlan": "STANDARD_MAP",
            "eventCode": event,
            "closeTag": "PARTIAL" if event == "EXIT_TP" else "FULL",
            "updatedStop": sl,
            "reasonPrimary": reason,
            "runnerStillValid": True if reason == "KEEP" else False,
            "edgePreservationScore": 0.9 if reason == "KEEP" else 0.4,
            "exitUrgency": urgency,
            "exitMode": "ORDER_EXEC" if event != "NONE" else "NONE"
        }
        
        return SaidasProOutput(**output).model_dump()
