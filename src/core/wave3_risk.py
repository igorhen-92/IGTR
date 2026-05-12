import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class InstitutionalRiskEngine:
    """
    Motor de Risco Soberano.
    Nenhuma ordem passa para o broker sem aprovação deste motor.
    """
    
    # === CONFIGURAÇÃO INSTITUCIONAL (Limites Hard-Coded para Governança) ===
    MAX_LOSS_PER_TRADE_PCT = 0.02      # 2% do capital por trade
    MAX_LOSS_PER_DAY_PCT = 0.05        # 5% do capital por dia
    MAX_CORRELATED_EXPOSURE = 0.40     # 40% máximo num único cluster
    STALE_SIGNAL_THRESHOLD_SEC = 300   # 5 minutos: sinal com mais de 5 min é obsoleto
    KILL_SWITCH_ACTIVE = False         # Desliga tudo. Ativável por humano.

    @classmethod
    def activate_kill_switch(cls):
        """EMERGÊNCIA: Desliga todas as execuções imediatamente."""
        cls.KILL_SWITCH_ACTIVE = True
        logger.critical("[KILL SWITCH] ATIVADO. Nenhuma ordem será enviada.")

    @classmethod
    def deactivate_kill_switch(cls):
        """Humano desliga o Kill Switch após análise."""
        cls.KILL_SWITCH_ACTIVE = False
        logger.warning("[KILL SWITCH] DESATIVADO por comando humano.")

    @classmethod
    def check_risk(
        cls,
        signal_timestamp: datetime,
        trade_risk_pct: float,
        daily_loss_pct: float,
        cluster_exposure_pct: float,
        capital: float = 100000.0
    ) -> Dict[str, Any]:
        """
        Checklist completo de risco. Retorna veredicto e detalhes de cada check.
        """
        now = datetime.now(timezone.utc)
        
        # 1. Kill Switch
        kill_switch_ok = not cls.KILL_SWITCH_ACTIVE
        
        # 2. Stale Signal Detection
        if signal_timestamp.tzinfo is None:
            signal_timestamp = signal_timestamp.replace(tzinfo=timezone.utc)
        signal_age_sec = (now - signal_timestamp).total_seconds()
        stale_signal_ok = 0 <= signal_age_sec <= cls.STALE_SIGNAL_THRESHOLD_SEC
        
        # 3. Max Loss Per Trade
        max_loss_trade_ok = trade_risk_pct <= cls.MAX_LOSS_PER_TRADE_PCT
        
        # 4. Max Loss Per Day
        max_loss_day_ok = daily_loss_pct <= cls.MAX_LOSS_PER_DAY_PCT
        
        # 5. Correlated Exposure
        correlated_exposure_ok = cluster_exposure_pct <= cls.MAX_CORRELATED_EXPOSURE
        
        # Veredicto
        all_checks = [kill_switch_ok, stale_signal_ok, max_loss_trade_ok, max_loss_day_ok, correlated_exposure_ok]
        verdict = "APPROVED" if all(all_checks) else "REJECTED"
        
        rejection_reason = None
        if not kill_switch_ok:
            rejection_reason = "KILL_SWITCH_ACTIVE"
            verdict = "KILL_SWITCH"
        elif not stale_signal_ok:
            rejection_reason = f"STALE_SIGNAL: {signal_age_sec:.0f}s old (max {cls.STALE_SIGNAL_THRESHOLD_SEC}s)"
        elif not max_loss_trade_ok:
            rejection_reason = f"MAX_LOSS_TRADE: {trade_risk_pct:.2%} > {cls.MAX_LOSS_PER_TRADE_PCT:.2%}"
        elif not max_loss_day_ok:
            rejection_reason = f"MAX_LOSS_DAY: {daily_loss_pct:.2%} > {cls.MAX_LOSS_PER_DAY_PCT:.2%}"
        elif not correlated_exposure_ok:
            rejection_reason = f"CORRELATED_EXPOSURE: {cluster_exposure_pct:.2%} > {cls.MAX_CORRELATED_EXPOSURE:.2%}"
        
        return {
            "verdict": verdict,
            "rejection_reason": rejection_reason,
            "kill_switch_ok": kill_switch_ok,
            "stale_signal_ok": stale_signal_ok,
            "max_loss_trade_ok": max_loss_trade_ok,
            "max_loss_day_ok": max_loss_day_ok,
            "correlated_exposure_ok": correlated_exposure_ok,
            "signal_age_sec": round(signal_age_sec, 1)
        }
