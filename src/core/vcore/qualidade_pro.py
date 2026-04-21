from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum

@dataclass
class QualityPack:
    base_score: float # 0 a 100 cru
    adjusted_score: float # Processado via Penalidades Bayesianas
    continuation_score: float
    fragility_score: float 
    execution_score: float
    quality_stability_score: float # Desvio padrão das qualidades recentes
    state_confidence: float # Nível de clareza do ambiente (100 = Limpo, 0 = Caos Nebuloso)
    penalties_applied: List[str] = field(default_factory=list)

class QualidadePro:
    """
    Biblioteca 7: Qualidade Penalizadora e Integradora.
    Morte ao "FiltrosPro" monolítico de bloco: aqui a análise não é Sim/Não.
    Ela herda o (Sinal + MacroContexto + ContextoGrupo + Contexto).
    O Ativo passa por moagem onde os agravantes reduzem pontuações de confiança por peso não linear.
    """
    def __init__(self):
        self.maximum_allowable_penalty = 80.0

    def calculate_integrated_quality(self, signal_quality: float, macro_state: str, group_state: str, local_fragility: float) -> QualityPack:
        """
        Gera o Quality Score Dinâmico usando Soft Penalties.
        """
        base = signal_quality
        adjusted = base
        penalties = []
        
        # Penalidade 1: Macro Headwind (Corta 30% da pureza da nota base)
        if macro_state == "HEADWIND":
            penalty_val = base * 0.30
            adjusted -= penalty_val
            penalties.append(f"MACRO_HEADWIND (-{penalty_val:.1f})")
            
        # Penalidade 2: Movimento Esticado
        if local_fragility > 75.0:
            penalty_val = base * 0.25
            adjusted -= penalty_val
            penalties.append(f"HIGH_FRAGILITY_EXHAUSTION (-{penalty_val:.1f})")
            
        # Penalidade 3: Liquidez Fraca ou Caos
        # (Mock)
        
        # Confidence decair rapidamente ser há muitas penalidades de naturezas diferentes
        confidence = 100.0 - (len(penalties) * 15.0)

        return QualityPack(
            base_score=base,
            adjusted_score=max(0.0, min(100.0, adjusted)),
            continuation_score=max(0.0, min(100.0, base * 0.8)),
            fragility_score=max(0.0, min(100.0, local_fragility)),
            execution_score=95.0, # (Depende da liquidez/slippage)
            quality_stability_score=88.0,
            state_confidence=max(0.0, min(100.0, confidence)),
            penalties_applied=penalties
        )
