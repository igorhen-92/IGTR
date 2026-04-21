from typing import Dict, Any, List
from dataclasses import dataclass

@dataclass
class AblationEvidence:
    feature_name: str
    baseline_sharpe: float
    ablated_sharpe: float
    incremental_damage: float # Damage causado ao remover a feature
    is_critical: bool

class AblationPro:
    """
    Laboratório de Detecção de Dano Incremental.
    Sistematicamente "desliga" variáveis que a LLM inventou para provar se elas 
    eram o driver do Alfa, ou apenas lixo cosmético que gerou Overfit.
    """
    def __init__(self):
        pass

    def run_ablation_check(self, baseline_sharpe: float, ablated_sharpe: float, feature_name: str) -> AblationEvidence:
        """
        Se desligar o [RSI Filter] o Sharpe vai de 1.5 pra 1.4: Dano Baixo. 
        IA Overfitou. Corta a regra para baratear o custo computacional.
        """
        damage = max(0.0, baseline_sharpe - ablated_sharpe)
        damage_pct = damage / baseline_sharpe if baseline_sharpe > 0 else 0.0
        
        is_critical = damage_pct > 0.15 # Se matar a variavel destroi 15% do Sharpe, ela é a base do Alfa.
        
        return AblationEvidence(
             feature_name=feature_name,
             baseline_sharpe=baseline_sharpe,
             ablated_sharpe=ablated_sharpe,
             incremental_damage=damage_pct,
             is_critical=is_critical
        )
