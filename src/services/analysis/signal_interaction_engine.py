from typing import List, Dict

class SignalInteractionEngine:
    """
    IGTR Signal Interaction Engine (B6.2).
    Gerencia a combinação de sinais de múltiplos setups para o mesmo ativo.
    """
    
    @staticmethod
    def weigh_signals(signals: List[Dict]) -> Dict:
        """
        Aplica pesos baseados na qualidade e no setup.
        Se houver sinais conflitantes (BUY e SELL), o motor neutraliza a posição.
        """
        if not signals: return {}
        
        directions = [s.get("direction") for s in signals]
        if "BUY" in directions and "SELL" in directions:
             return {"decision": "NEUTRAL", "reason": "Conflicting signals detected"}
        
        # Consolidação simples por média de qualidade
        avg_quality = sum(s.get("quality_score", 0) for s in signals) / len(signals)
        
        return {
            "decision": "BUY" if "BUY" in directions else "SELL" if "SELL" in directions else "NEUTRAL",
            "composite_quality": round(avg_quality, 2),
            "signal_count": len(signals)
        }
