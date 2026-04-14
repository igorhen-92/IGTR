from typing import Dict, Any
from src.utils.logger import base_logger as logger

class AdvisoryEngine:
    """
    Qualitative layer that interprets scores and signals to provide a technical advice (Conselho).
    Focuses on explainability and consistency.
    """
    
    @staticmethod
    def generate_advice(score_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes the score and breakdown to provide a text advice and consistency flag.
        """
        total_score = score_data["total_score"]
        breakdown = score_data["breakdown"]
        
        # Simple threshold-based advice
        if total_score >= 0.7:
            advice = "FORTE TENDÊNCIA DE ALTA: Sinais convergem para momentum de compra."
            is_consistent = True
        elif total_score >= 0.4:
            advice = "TENDÊNCIA MODERADA: Alinhamento parcial entre indicadores."
            is_consistent = True
        elif total_score > 0:
            advice = "SINAIS FRÁGEIS: Baixa convergência entre os componentes do score."
            is_consistent = False
        else:
            advice = "SEM SINAIS DE ENTRADA: Condições desfavoráveis ou neutras."
            is_consistent = True

        # Custom observation for outliers
        num_positive_signals = sum(1 for s in breakdown.values() if s["signal_value"] > 0)
        observations = []
        if total_score > 0.5 and num_positive_signals == 1:
            observations.append("ALERTA: Score alto baseado em um único sinal isolado.")
        
        return {
            "advice": advice,
            "is_consistent": is_consistent,
            "observations": " | ".join(observations) if observations else "Consistentes"
        }
