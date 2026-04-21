from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

class ExitMode(Enum):
    TARGET_HIT = "TARGET_HIT"
    STOP_LOSS = "STOP_LOSS"
    TIME_EXPIRED = "TIME_EXPIRED"
    REGIME_PULL = "REGIME_PULL"
    KILL_SWITCH = "KILL_SWITCH"
    TRAILING_STOP = "TRAILING_STOP"
    TWAP_PARTIAL = "TWAP_PARTIAL"
    OPEN = "OPEN"

@dataclass
class ExitEventCode:
    exit_mode: ExitMode
    code: str
    urgency_level: int # 0 (Relaxed) to 100 (Immediate dump)

@dataclass
class SaidasResult:
    is_terminal: bool
    event_code: ExitEventCode
    reason_primary: str
    edge_decay_score: float
    trade_survival_score: float
    protection_efficiency_score: float
    updated_stop: Optional[float] = None

class SaidasPro:
    """
    Biblioteca 12: Regimes de Manutenção, Proteção e Encerramento.
    Responde à deterioração do Edge com KillSwitches. Não modifica o Risco Inicial.
    """
    def __init__(self, time_limit_bars: int = 15):
        self.time_limit_bars = time_limit_bars

    def evaluate_exit_conditions(self, current_price: float, bars_in_trade: int, stop_atual: float, target_atual: float, regime_state: str, is_long: bool) -> SaidasResult:
        """Avalia candle-a-candle a sobrevivência do ecossistema do Trade."""
        
        # 1. Physical Hits
        if is_long and current_price <= stop_atual:
            return SaidasResult(True, ExitEventCode(ExitMode.STOP_LOSS, "SL_HIT", 100), "Stop Físico Cruzado", 1.0, 0.0, 1.0)
        if not is_long and current_price >= stop_atual:
            return SaidasResult(True, ExitEventCode(ExitMode.STOP_LOSS, "SL_HIT", 100), "Stop Físico Cruzado", 1.0, 0.0, 1.0)
            
        if is_long and current_price >= target_atual:
            return SaidasResult(True, ExitEventCode(ExitMode.TARGET_HIT, "TP_HIT", 10), "Alvo Final Cheio", 0.0, 100.0, 1.0)
        if not is_long and current_price <= target_atual:
            return SaidasResult(True, ExitEventCode(ExitMode.TARGET_HIT, "TP_HIT", 10), "Alvo Final Cheio", 0.0, 100.0, 1.0)

        # 2. Edge Decay (Time Limit)
        if bars_in_trade >= self.time_limit_bars:
             return SaidasResult(True, ExitEventCode(ExitMode.TIME_EXPIRED, "TIME_LB", 80), "Limite Temporal Esgotado", 0.8, 10.0, 0.5)

        # 3. Macro KillSwitch (Se o contexto despencou para CHOQUE DURANTE o trade)
        if regime_state == "SHOCK":
             return SaidasResult(True, ExitEventCode(ExitMode.KILL_SWITCH, "MACRO_SHOCK", 95), "Invalidação Estrutural. Evacuação.", 0.9, 5.0, 0.1)
             
        # 4. Trailing Saudável
        return SaidasResult(False, ExitEventCode(ExitMode.OPEN, "HOLD", 0), "Manter Vivo", 0.1, 90.0, 0.9)

    def calculate_breakeven_trigger(self, current_price: float, entry_price: float, current_stop: float, atr: float, risk_ratio: float, is_long: bool) -> float:
        """
        Garante a Lei Zero de Capital Preservado: Se o preço andou >= N vezes o Risco/ATR, stop deve colar na entrada.
        """
        epsilon = 1e-6
        if is_long:
            if current_price >= entry_price + (atr * risk_ratio):
                return max(current_stop, entry_price + epsilon)
        else:
            if current_price <= entry_price - (atr * risk_ratio):
                return min(current_stop, entry_price - epsilon)
        return current_stop

    def calculate_twap_fractional_exit(self, intended_qty: int, market_volume_window: float, urgency: float) -> int:
        """
        Execução Institucional: Ao invés de despejar o lote inteiro no alvo (gerando slippage massivo),
        fraciona a saída via Time-Weighted Average Price em múltiplos blocos dependendo da urgência.
        Ex: Num Swing Trade, se o Alvo é atingido, o robô não vende 100%, vende no limite do book.
        """
        if urgency >= 90.0: return intended_qty # Pânico: Despeja a mercado (Flash Crash)
        
        # Num mercado normal (urgência baixa), fatiamos em porções <= 0.5% do volume janela
        max_safe_slice = int(market_volume_window * 0.005)
        if max_safe_slice <= 0: max_safe_slice = 100 # Default mínimo B3
        
        return min(intended_qty, max_safe_slice)

    def calculate_monotonic_trail(self, current_stop: float, current_price: float, atr: float, is_long: bool) -> float:
        """Garante que o StopLoss nunca afaste de um Breakeven, apenas se aproxime unidirecionalmente."""
        if is_long:
            new_trail = current_price - (atr * 2)
            return max(current_stop, new_trail) # Monotonic: Só pode subir
        else:
            new_trail = current_price + (atr * 2)
            return min(current_stop, new_trail) # Monotonic: Só pode descer
