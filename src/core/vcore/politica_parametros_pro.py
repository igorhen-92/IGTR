from dataclasses import dataclass
from typing import Optional
from src.core.vcore.avaliacao_pro import EvaluationDecisionPack
from src.core.vcore.contexto_pro import LocalContextPack

@dataclass
class OperationalParametersPack:
    stop_nominal: float 
    tp1_nominal: float
    tp2_nominal: float
    be_trigger_nominal: float
    trail_atr_mult: float
    ctx_sensitivity: float

class PoliticaParametrosPro:
    """
    Biblioteca 10: Parametrização semântica.
    Dita onde moram os limites teóricos dinâmicos (Stops e Alvos) baseados na Volatilidade e não em suposições estáticas.
    Ela calcula preços. NÃO executa trades.
    """
    def __init__(self, atr_period: int = 14):
        self.atr_period = atr_period

    def design_parameters(self, entry_price: float, atr_value: float, is_long: bool, decision: EvaluationDecisionPack, context: LocalContextPack) -> OperationalParametersPack:
        """
        Desenha o campo de batalha da execução.
        """
        # Exemplo Simples Adaptativo: 
        # Se for um Swing Agressivo, alarga o Stop e foca no TP2.
        # Se for um Swing de alta Fragilidade, aperta o BreakEven.
        direction_mult = 1.0 if is_long else -1.0
        
        # Stop Base Clássico Chandelier/ATR (2.5 Multiplier)
        stop_dist = atr_value * 2.5
        
        if context.fragility_state > 70.0:
            # Ativo esticado, o stop deve ser ainda maior (evitar violinadas brutas) ou mais curto (zero loss mode)
            # Doutrina IGTR: Esticado demais não ganha folga, ganha Kill Switch. Stop Aperta.
            stop_dist = atr_value * 1.5 
            
        stop_nominal = entry_price - (stop_dist * direction_mult)
        
        # Alvos
        tp1_dist = stop_dist * 1.5 # Risco Retorno base 1.5 para 1
        tp1_nominal = entry_price + (tp1_dist * direction_mult)
        
        tp2_nominal = entry_price + (stop_dist * 3.0 * direction_mult)
        
        # Break-Even dispara suave antes do TP1 se a decisão for defensiva
        be_dist = tp1_dist * 0.8
        be_trigger = entry_price + (be_dist * direction_mult)

        return OperationalParametersPack(
            stop_nominal=stop_nominal,
            tp1_nominal=tp1_nominal,
            tp2_nominal=tp2_nominal,
            be_trigger_nominal=be_trigger,
            trail_atr_mult=1.5,
            ctx_sensitivity=0.8 # Responsividade aos decaimentos de Edge
        )
