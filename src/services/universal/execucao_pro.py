from enum import Enum
from typing import Dict, Any, List
from datetime import datetime

class PositionStatus(Enum):
    OPEN = "OPEN"
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    CLOSE_PENDING = "CLOSE_PENDING"
    CLOSED = "CLOSED"

class ExecucaoPro:
    """
    IGTR Universal Library: ExecucaoPro.
    Role: Manages the operational state machine of a position.
    Faz: lifecycle, status transition, operational halting.
    Nao Faz: TP/SL semantics, Exit reasoning, Sizing.
    """
    
    def __init__(self, position_id: int, initial_status: str = "OPEN"):
        self.position_id = position_id
        self.status = PositionStatus(initial_status)
        self.transition_log = []
        self._log_transition(None, self.status)

    def _log_transition(self, old: PositionStatus, new: PositionStatus):
        self.transition_log.append({
            "from": old.value if old else None,
            "to": new.value,
            "ts": datetime.utcnow().isoformat()
        })

    def update_status(self, new_status: str):
        old = self.status
        self.status = PositionStatus(new_status)
        self._log_transition(old, self.status)

    def get_state_snapshot(self) -> Dict[str, Any]:
        return {
            "positionId": self.position_id,
            "currentStatus": self.status.value,
            "isHalted": self.status == PositionStatus.SUSPENDED,
            "stateTransitionLog": self.transition_log,
            "operationMode": "LIVE" if self.status in [PositionStatus.OPEN, PositionStatus.ACTIVE] else "STALLED"
        }
