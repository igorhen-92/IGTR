from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum
from src.core.vcore.qualidade_pro import QualityPack

class DecisionClass(Enum):
    PREMIUM = "PREMIUM"
    STANDARD = "STANDARD"
    EXPLORATORY = "EXPLORATORY"
    DEFENSIVE = "DEFENSIVE"
    REJECTED = "REJECTED"

@dataclass
class EvaluationDecisionPack:
    allow_trade: bool
    decision_class: DecisionClass
    decision_confidence: float # Confiança soberana combinada final 
    risk_intent: str # Vontade gerencial orgulhosa (Ex: 'FULL_SWING', 'QUICK_HIT')
    reject_reason_pack: List[str]

class AvaliacaoPro:
    """
    Biblioteca 8: O Veredito de Aceitação (O Juiz).
    Recebe os Scores limpos e purificados do QualidadePro. 
    Lê o Profile Strategy (Conservador/Agressivo). Decide friamente o GO/NO-GO final. NÃO manipula volume de cotas (lot/size).
    """
    def __init__(self, doctrine_validation_bias: float = 0.5):
        self.validation_bias = doctrine_validation_bias
        self.min_score_required = 40.0 + (doctrine_validation_bias * 20.0) # Bias 0.8 -> Min Score = 56.0

    def render_verdict(self, quality_pack: QualityPack) -> EvaluationDecisionPack:
        """
        Martelo da execução. Nenhuma sub-rotina abaixo discute mais com as premissas deste veredito.
        """
        reasons = []
        allow = True
        d_class = DecisionClass.STANDARD
        
        if quality_pack.state_confidence < 50.0:
            allow = False
            reasons.append("LOW_STATE_CONFIDENCE_MULTIPLE_FAILURES")
            d_class = DecisionClass.REJECTED
            
        elif quality_pack.adjusted_score < self.min_score_required:
            allow = False
            reasons.append(f"SCORE_BELOW_DOCTRINE_REQUIREMENT ({quality_pack.adjusted_score} < {self.min_score_required})")
            d_class = DecisionClass.REJECTED
            
        elif quality_pack.adjusted_score >= 85.0 and quality_pack.state_confidence >= 80.0:
            d_class = DecisionClass.PREMIUM

        return EvaluationDecisionPack(
            allow_trade=allow,
            decision_class=d_class,
            decision_confidence=quality_pack.adjusted_score,
            risk_intent="FULL_SWING" if d_class == DecisionClass.PREMIUM else "REDUCED",
            reject_reason_pack=reasons
        )

    def calculate_oos_fitness_score(self, backtest_results_array) -> float:
        """
        MOTOR ARCH 3.0: O Score Multi-Métrico Institucional.
        O Backtester original do PineScript rodava o Net Profit simples.
        Esta biblioteca penaliza severamente o Sharpe Ratio < 1 e MaxDD altos.
        Se um Setup teve "sorte" em poucos trades, o Score despenca por falta de df (Grau de Liberdade).
        """
        import numpy as np
        
        if not backtest_results_array or len(backtest_results_array) < 10:
            return 10.0 # Rejeição automática por Sample Size pequeno
            
        returns = np.array(backtest_results_array)
        mean_ret = np.mean(returns)
        std_ret = np.std(returns)
        
        sharpe = (mean_ret / std_ret) if std_ret > 0 else 0.0
        win_rate = len(returns[returns > 0]) / len(returns)
        
        # Penalizaçaõ de Drawdown OOS implícita (Simulada para trades isolados)
        cum_ret = np.cumsum(returns)
        running_max = np.maximum.accumulate(cum_ret)
        drawdowns = cum_ret - running_max
        max_dd = np.min(drawdowns) if len(drawdowns) > 0 else 0
        
        # O Multi-Metric Score Institucional: Ganho Absoluto não impressiona, Consistência Sim.
        score = 0.0
        score += (win_rate * 40.0)
        score += min(sharpe * 20.0, 40.0) # Sharpe 2.0 = 40 pontos
        
        if abs(max_dd) > 0.15: # Drawdowns duros matam o Setup
            score -= 30.0
            
        return max(0.0, min(100.0, score))
