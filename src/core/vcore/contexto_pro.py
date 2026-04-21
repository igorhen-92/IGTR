from dataclasses import dataclass
from typing import Dict, List
from enum import Enum

class LocalRegime(Enum):
    TREND_BULL = "TREND_BULL"
    TREND_BEAR = "TREND_BEAR"
    RANGE_CHOP = "RANGE_CHOP"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    SHOCK = "SHOCK" 
    LOW_VOL_CONSOLIDATION = "LOW_VOL_CONSOLIDATION"

class ExecutionDifficulty(Enum):
    EASY_FLOW = "EASY_FLOW"
    TOXIC = "TOXIC" # Cheio de overlaps e falsos rompimentos.

@dataclass
class LocalContextPack:
    regime: LocalRegime
    mtf_alignment: bool # TimeFrames maiores concordam na direção
    fragility_state: float # Nível de desgaste do movimento (0=novo, 100=exausto/esticado)
    execution_difficulty: ExecutionDifficulty
    liquidity_score: float # Se esvaziou o book
    runner_potential: float

class ContextoPro:
    """
    Biblioteca 6: Regime e Ambiente Final do Ativo.
    Aqui analisamos puramente a história do ativo (Trend, Volatividade, Liquidez). 
    Expurgou as avaliações Macro (Bib 4) e Setorial (Bib 5) herdando a semântica mais pura.
    """
    def __init__(self, asset_symbol: str):
        self.asset = asset_symbol

    def build_local_environment(self, candles: List[Dict]) -> LocalContextPack:
        """
        Aperta os 6 regimes do Pine legacy, limpados em dataclass estrita.
        """
        # Mock logic
        regime = LocalRegime.TREND_BULL
        mtf_align = True
        
        # Um ativo com 8 candles de alta consecutivos em swing possui Fragility massiva (risco de reversão/correção)
        fragility = 80.0 
        
        return LocalContextPack(
            regime=regime,
            mtf_alignment=mtf_align,
            fragility_state=fragility,
            execution_difficulty=ExecutionDifficulty.EASY_FLOW,
            liquidity_score=95.0,
            runner_potential=35.0  # Movimento esticado reduz potencial de correr muito sem realizar antes
        )
