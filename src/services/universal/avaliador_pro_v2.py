import pandas as pd
from typing import Dict, Tuple
from pydantic import BaseModel
from src.services.universal.contexto_pro_v2 import ContextoPack

class AvalResult(BaseModel):
    permitir: bool
    motivo_cod: str
    score_ajustado: float
    size_mult: float
    detalhe: str

class AvaliadorProV2:
    """
    AvaliadorPro v2.0 - O Gate de Aprovação Institucional.
    Superior a corretoras: Filtros dinâmicos pós-sinal + Scoring de Robustez.
    """
    
    def __init__(self):
        self.score_min_entrada = 55.0
        self.penalidade_shock = -25.0
        self.penalidade_low_liq = -15.0
        self.bonus_trend_alignment = 10.0

    def avaliar(self, sig_metodo: str, sig_dir: int, ctx: ContextoPack) -> AvalResult:
        permitir = True
        motivo = "OK"
        detalhe = []
        
        # 1. Hard Blocks (Mitigação de Fragilidade)
        if ctx.shock_flag:
            permitir = False
            motivo = "BLK_SHOCK"
            detalhe.append("SHOCK_DETECTED")
            
        if ctx.regime_id == "CHOP":
            # Permite apenas sinais específicos em consolidação? (Não na v1.0)
            permitir = False
            motivo = "BLK_CHOP"
            detalhe.append("MARKET_COMPRESSION")

        if ctx.liquidez == "baixa":
            permitir = False
            motivo = "BLK_LOW_LIQ"
            detalhe.append("INSUFFICIENT_LIQUIDITY")

        # 2. Score Ajustado (Fine-Tuning)
        score_adj = ctx.context_score
        
        # Penalidade por divergência de tendência micro vs macro
        if ctx.tendencia_principal != ctx.micro_tendencia:
            score_adj -= 10.0
            detalhe.append("TREND_DIVERGENCE")
            
        # Bônus por alinhamento total
        if ctx.tendencia_principal == ctx.micro_tendencia and ctx.tendencia_principal != "lateral":
            score_adj += self.bonus_trend_alignment
            detalhe.append("FULL_TREND_ALIGNMENT")

        # 3. Decision Final
        if permitir and score_adj < self.score_min_entrada:
            permitir = False
            motivo = "BLK_LOW_SCORE"
            detalhe.append(f"SCORE_BELOW_MIN({score_adj})")

        # 4. Sizing (Superior a ferramentas comuns)
        # Sizing proporcional à confiança do score
        score_adj = max(0, min(100, score_adj))
        size_mult = max(0.2, min(1.0, (score_adj / 100.0) ** 1.5))
        
        return AvalResult(
            permitir=permitir,
            motivo_cod=motivo,
            score_ajustado=round(score_adj, 2),
            size_mult=round(size_mult, 2),
            detalhe="|".join(detalhe)
        )
