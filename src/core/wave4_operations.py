import logging
from datetime import datetime, timezone, timedelta, time
from typing import Dict, Any
import pytz

logger = logging.getLogger(__name__)

# Feriados B3 2026 (Lista parcial - expandir conforme necessário)
B3_HOLIDAYS_2026 = [
    "2026-01-01", "2026-02-16", "2026-02-17", "2026-04-03",
    "2026-04-21", "2026-05-01", "2026-06-04", "2026-09-07",
    "2026-10-12", "2026-11-02", "2026-11-15", "2026-12-25"
]

class TradingSessionEngine:
    """
    Motor de Sessão Operacional.
    Controla janela de mercado, holiday guard, cutoff intraday, overnight exposure.
    """
    
    BRT = pytz.timezone("America/Sao_Paulo")
    MARKET_OPEN_TIME = time(10, 0)   # 10:00 BRT
    MARKET_CLOSE_TIME = time(17, 0)  # 17:00 BRT
    ENTRY_CUTOFF_MINUTES = 30        # 30 min antes do close = só saídas

    @classmethod
    def get_market_phase(cls, now: datetime = None) -> Dict[str, Any]:
        """Retorna a fase atual do mercado B3."""
        if now is None:
            now = datetime.now(cls.BRT)
        elif now.tzinfo is None:
            now = cls.BRT.localize(now)
        else:
            now = now.astimezone(cls.BRT)

        today_str = now.strftime("%Y-%m-%d")
        current_time = now.time()
        
        # Holiday Guard
        if today_str in B3_HOLIDAYS_2026 or now.weekday() >= 5:
            return {
                "phase": "HOLIDAY",
                "can_enter": False,
                "can_exit": False,
                "reason": "Mercado fechado (feriado ou fim de semana)"
            }
        
        # Pre-Market
        if current_time < cls.MARKET_OPEN_TIME:
            return {
                "phase": "PRE_MARKET",
                "can_enter": False,
                "can_exit": False,
                "reason": f"Mercado abre às {cls.MARKET_OPEN_TIME}"
            }
        
        # Post-Market
        if current_time >= cls.MARKET_CLOSE_TIME:
            return {
                "phase": "CLOSED",
                "can_enter": False,
                "can_exit": False,
                "reason": "Mercado fechado"
            }
        
        # Cutoff (30 min antes do close)
        cutoff_time = (datetime.combine(now.date(), cls.MARKET_CLOSE_TIME) - timedelta(minutes=cls.ENTRY_CUTOFF_MINUTES)).time()
        if current_time >= cutoff_time:
            return {
                "phase": "CUTOFF",
                "can_enter": False,
                "can_exit": True,
                "reason": f"Cutoff intraday: apenas saídas permitidas (close em {cls.ENTRY_CUTOFF_MINUTES} min)"
            }
        
        # Market Open
        return {
            "phase": "OPEN",
            "can_enter": True,
            "can_exit": True,
            "reason": "Mercado aberto"
        }

    @classmethod
    def check_overnight_exposure(cls, open_positions: int) -> Dict[str, Any]:
        """Verifica se há posições abertas no fechamento (exposição overnight)."""
        if open_positions > 0:
            return {
                "has_overnight": True,
                "open_positions": open_positions,
                "severity": "HIGH" if open_positions > 3 else "MEDIUM",
                "action": "ALERT_OPERATOR"
            }
        return {"has_overnight": False, "open_positions": 0, "severity": "NONE", "action": "NONE"}
