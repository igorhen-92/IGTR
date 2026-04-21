from dataclasses import dataclass, field
from enum import Enum
from typing import List

class TradeState(Enum):
    PENDING = "PENDING"
    ACTIVE = "ACTIVE"
    PARTIAL = "PARTIAL"
    CLOSED_WIN = "CLOSED_WIN"
    CLOSED_LOSS = "CLOSED_LOSS"
    CLOSED_BE = "CLOSED_BE"
    ABORTED = "ABORTED"

@dataclass
class PositionState:
    trade_id: str
    state: TradeState
    entry_price: float
    qty_initial: int
    qty_remaining: int
    current_stop: float
    current_target: float
    be_armed: bool
    trail_armed: bool
    execution_status: str # Ex: "OK", "FAILED", "SLIPPAGE_WARNING"

class ExecucaoPro:
    """
    Biblioteca 11: O Coração da State Machine (Execução Agnóstica).
    Onde ficam os registros em MEMÓRIA do andamento da posição com backup em REDIS/Cache persistente.
    Garante IDEMPOTÊNCIA: Impossível mandar dobrar um TP que já foi acionado em milissegundos anteriores.
    """
    def __init__(self, use_redis_fallback: bool = True):
        # Database Volátil em Memória com Redundância
        self.active_positions = {}
        self.use_redis_fallback = use_redis_fallback
        self.cache_file = "C:/Projetos/IGTR/active_positions_cache.json"
        self._load_state_from_cache()

    def _load_state_from_cache(self):
        """Simula a restauração das posições Vivas do Redis para RAM após Pod Reboot."""
        import json, os
        if self.use_redis_fallback and os.path.exists(self.cache_file):
             try:
                 with open(self.cache_file, "r") as f:
                     raw = json.load(f)
                     for k, v in raw.items():
                         v['state'] = TradeState(v['state'])
                         self.active_positions[k] = PositionState(**v)
             except Exception: pass

    def _persist_state(self):
        """Salva a máquina de estados em cache persistente."""
        import json
        if self.use_redis_fallback:
             try:
                 dump = {k: v.__dict__.copy() for k, v in self.active_positions.items()}
                 for k, v in dump.items():
                      v['state'] = v['state'].value
                 with open(self.cache_file, "w") as f:
                      json.dump(dump, f)
             except Exception: pass

    def register_new_trade(self, trade_id: str, entry: float, qty: int, stop: float, target: float) -> PositionState:
        """
        Grava a nova posição de forma protegida.
        """
        if trade_id in self.active_positions:
            # Reversal Guardrails e Idempotência:
            return self.active_positions[trade_id] 
            
        pos = PositionState(
            trade_id=trade_id,
            state=TradeState.ACTIVE,
            entry_price=entry,
            qty_initial=qty,
            qty_remaining=qty,
            current_stop=stop,
            current_target=target,
            be_armed=False,
            trail_armed=False,
            execution_status="OK"
        )
        self.active_positions[trade_id] = pos
        self._persist_state()
        return pos
        
    def enforce_monotonic_stop(self, trade_id: str, proposed_new_stop: float, is_long: bool) -> PositionState:
        """
        Garante a Regra Universal: Um stop nunca pode virar pó ou recuar pro prejuízo original. 
        """
        if trade_id not in self.active_positions:
            raise KeyError(f"Trade {trade_id} ghost/não mapeado. Reject de Execução.")
            
        pos = self.active_positions[trade_id]
        
        # Regra Monotônica (com tolerância de precisão p/ float noise)
        epsilon = 1e-6
        if is_long:
            if (proposed_new_stop - pos.current_stop) > epsilon:
                pos.current_stop = proposed_new_stop
        else:
            if (pos.current_stop - proposed_new_stop) > epsilon:
                pos.current_stop = proposed_new_stop
                
        return pos
