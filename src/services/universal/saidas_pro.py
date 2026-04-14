from typing import Dict, Any

class SaidasPro:
    """
    IGTR Universal Library: SaidasPro.
    Role: Semantic reasoning for position exiting.
    Faz: TP, SL, BE, Trail, TS, Exit Reason.
    Nao Faz: State management, Execution, Sizing.
    """
    
    @staticmethod
    def evaluate_exit(position_data: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes price action against targets.
        """
        current_price = market_data.get("price")
        entry_price = position_data.get("entryPrice")
        tp = position_data.get("takeProfit")
        sl = position_data.get("stopLoss")
        
        should_exit = False
        reason = "KEEP"
        
        if current_price >= tp:
            should_exit = True
            reason = "TAKE_PROFIT"
        elif current_price <= sl:
            should_exit = True
            reason = "STOP_LOSS"
            
        return {
            "shouldExit": should_exit,
            "exitReason": reason,
            "exitPriority": "CRITICAL" if reason == "STOP_LOSS" else "NORMAL",
            "suggestedExitPrice": current_price if should_exit else None,
            "semanticPack": {
                "pnl_pct": round((current_price / entry_price - 1) * 100, 2),
                "distance_to_tp": round(abs(tp - current_price), 4)
            }
        }
