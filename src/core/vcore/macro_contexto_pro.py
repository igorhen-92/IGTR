from dataclasses import dataclass
from typing import Dict, List
from enum import Enum

class MacroRiskState(Enum):
    STRONG_TAILWIND = "STRONG_TAILWIND" # Macro empurra a favor incisivamente
    NEUTRAL = "NEUTRAL"
    HEADWIND = "HEADWIND" # Andar contra a maré do Macro
    SEVERE_STRESS = "SEVERE_STRESS" # Risco Sistêmico generalizado (VIX alto absurdo)

@dataclass
class MacroContextPack:
    overall_state: MacroRiskState
    benchmark_trend: str
    yield_curve_threat: float # Grau de ameaça das taxas de juros (0 a 1)
    correlation_support: float # O quanto nosso projeto/ativo correlaciona com segurança à base

class MacroContextoPro:
    """
    Biblioteca 4: Macro Contexto.
    Desmembrada da "ContextoPro" do Pine. Foca puramente em IBOV, DXY, Curva de Juros.
    NÃO OLHA O GRÁFICO DA PETR4.
    """
    def __init__(self, proxy_pack: List[object]):
        self.proxies = proxy_pack

    def evaluate_macro_environment(self, active_signal_is_long: bool) -> MacroContextPack:
        """
        Retorna as restrições globais de Vento A Favor ou Contra baseadas em Proxies. 
        """
        # Mock de Regra Real: Se Média 200 IBOV e DI Futuro D+1 cedendo
        benchmark_bullish = True
        juros_stress = 0.2
        
        # Lógica de confluência
        if active_signal_is_long and benchmark_bullish:
            state = MacroRiskState.STRONG_TAILWIND
        elif not active_signal_is_long and benchmark_bullish:
            state = MacroRiskState.HEADWIND
        else:
            state = MacroRiskState.NEUTRAL
            
        if juros_stress > 0.8:
            state = MacroRiskState.SEVERE_STRESS

        return MacroContextPack(
            overall_state=state,
            benchmark_trend="BULLISH" if benchmark_bullish else "BEARISH",
            yield_curve_threat=juros_stress,
            correlation_support=0.85
        )
