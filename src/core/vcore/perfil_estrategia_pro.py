from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum

class HorizonType(Enum):
    DAYTRADE = "DAYTRADE"
    SWING = "SWING"
    POSITION = "POSITION"

class SignalStyle(Enum):
    TREND_FOLLOWING = "TREND_FOLLOWING"
    MEAN_REVERSION = "MEAN_REVERSION"
    BREAKOUT = "BREAKOUT"
    MIXED = "MIXED"

class RiskStyle(Enum):
    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"

class ExitStyle(Enum):
    FIXED_TARGET = "FIXED_TARGET"
    TRAILING = "TRAILING"
    TIME_BASED = "TIME_BASED"
    HYBRID = "HYBRID"

class RunnerPreference(Enum):
    PREFERS_SCALPING = "PREFERS_SCALPING" # Foge do trade rápido (Realização rápida)
    PARTIAL_RUNNER = "PARTIAL_RUNNER" # RP no meio do caminho, deixa saldo
    FULL_RUNNER = "FULL_RUNNER" # Tudo ou Nada no Edge

class OvernightPreference(Enum):
    FORBIDDEN = "FORBIDDEN"
    ALLOWED = "ALLOWED"
    REQUIRED = "REQUIRED"

@dataclass
class StrategyHorizonClass:
    horizon: HorizonType
    expected_hold_time_bars: int
    max_hold_time_bars: int

@dataclass
class StrategyDoctrinePack:
    project_id: str
    strategy_profile_id: str
    horizon_class: StrategyHorizonClass
    signal_style: SignalStyle
    risk_style: RiskStyle
    exit_style: ExitStyle
    runner_preference: RunnerPreference
    overnight_preference: OvernightPreference
    metrics_priority_pack: List[str] = field(default_factory=list)
    validation_bias: float = 0.5 # 0 = Permissive, 1 = Extremely strict
    trade_frequency_bias: float = 0.5 # 0 = Sniper, 1 = Machine Gun
    complexity_tolerance: float = 0.3 # 0 = Keep it ultra simple, 1 = Allows highly complex conditions

class PerfilEstrategiaPro:
    """
    Biblioteca 2: Perfil da Estratégia
    Define a "Doutrina Operacional" do Projeto, governando comportamentos institucionais.
    Um projeto de Swing Trade conservador barrará setups frenéticos que escapem desta Doutrina.
    """
    def __init__(self, project_id: str = "IGTR_SWING_B3"):
        self.project_id = project_id

    def fetch_doctrine(self, strategy_profile_id: str = "DEFAULT_SWING") -> StrategyDoctrinePack:
        """
        Retorna o manifesto de regras sob as quais todas as demais bibliotecas operam.
        """
        if self.project_id == "IGTR_SWING_B3":
            # Perfil Clássico Institucional
            horizon = StrategyHorizonClass(
                horizon=HorizonType.SWING,
                expected_hold_time_bars=8,
                max_hold_time_bars=45
            )
            
            return StrategyDoctrinePack(
                project_id=self.project_id,
                strategy_profile_id=strategy_profile_id,
                horizon_class=horizon,
                signal_style=SignalStyle.MIXED,
                risk_style=RiskStyle.MODERATE,
                exit_style=ExitStyle.HYBRID,
                runner_preference=RunnerPreference.PARTIAL_RUNNER,
                overnight_preference=OvernightPreference.ALLOWED,
                metrics_priority_pack=["Expectancy_BRL", "Sortino_Ratio", "Probability_Of_Backtest_Overfit_PBO", "OOS_Degradation_Score"],
                validation_bias=0.8, # Exige bastante nas Validações (Rigoroso contra Overfit)
                trade_frequency_bias=0.2, # Perfil mais cirúrgico (Sniper), evita overtrading
                complexity_tolerance=0.4  # Aceita um pouco de contexto, mas não "Spaghetti Rules"
            )
        
        raise ValueError(f"Profile {self.project_id} not explicitly mapped in PerfilEstrategiaPro.")
