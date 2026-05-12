import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class InstitutionalRiskEngine:
    """
    Motor de Risco Soberano com Kill Switch PERSISTENTE.
    Freeze state sobrevive restart, multi-worker, cron restart.
    """
    
    # === HARD LIMITS (imutáveis) ===
    MAX_LOSS_PER_TRADE_PCT = 0.02
    MAX_LOSS_PER_DAY_PCT = 0.05
    MAX_CORRELATED_EXPOSURE = 0.40
    STALE_SIGNAL_THRESHOLD_SEC = 300

    @classmethod
    def _get_active_freeze(cls, session=None, scope: str = "GLOBAL") -> Optional[dict]:
        """Consulta freeze ativo no banco. Persiste entre restarts."""
        if session is None:
            return None
        try:
            from src.models.wave4 import OperationalFreeze
            freeze = session.query(OperationalFreeze).filter_by(
                is_active=True, freeze_scope=scope
            ).first()
            if freeze:
                # Check expiration
                if freeze.freeze_expiration and freeze.freeze_expiration < datetime.now(timezone.utc):
                    freeze.is_active = False
                    freeze.deactivated_at = datetime.now(timezone.utc)
                    freeze.deactivated_by = "SYSTEM_EXPIRATION"
                    session.flush()
                    return None
                return {
                    "freeze_id": freeze.freeze_id,
                    "reason": freeze.freeze_reason,
                    "severity": freeze.freeze_severity,
                    "origin": freeze.freeze_origin,
                    "owner": freeze.owner_id
                }
        except Exception as e:
            logger.error(f"[RISK] Freeze check failed: {e}")
        return None

    @classmethod
    def activate_kill_switch(cls, session, reason: str = "Manual kill switch", 
                             owner: str = "HUMAN", scope: str = "GLOBAL",
                             severity: str = "CRITICAL", evidence_ref: str = None,
                             expiration: datetime = None):
        """Ativa freeze persistente no banco."""
        from src.models.wave4 import OperationalFreeze
        freeze = OperationalFreeze(
            freeze_scope=scope,
            freeze_reason=reason,
            freeze_severity=severity,
            freeze_origin=owner,
            is_active=True,
            freeze_expiration=expiration,
            owner_id=owner,
            evidence_ref=evidence_ref
        )
        session.add(freeze)
        session.flush()
        logger.critical(f"[KILL SWITCH] ATIVADO. Scope: {scope}. Reason: {reason}. Owner: {owner}.")
        return freeze.freeze_id

    @classmethod
    def deactivate_kill_switch(cls, session, scope: str = "GLOBAL", deactivated_by: str = "HUMAN"):
        """Desativa freeze persistente."""
        from src.models.wave4 import OperationalFreeze
        freezes = session.query(OperationalFreeze).filter_by(
            is_active=True, freeze_scope=scope
        ).all()
        count = 0
        for f in freezes:
            f.is_active = False
            f.deactivated_at = datetime.now(timezone.utc)
            f.deactivated_by = deactivated_by
            count += 1
        session.flush()
        logger.warning(f"[KILL SWITCH] DESATIVADO por {deactivated_by}. {count} freeze(s) desativados.")
        return count

    @classmethod
    def is_frozen(cls, session=None, scope: str = "GLOBAL") -> bool:
        """Check rápido: há freeze ativo?"""
        return cls._get_active_freeze(session, scope) is not None

    @classmethod
    def check_risk(
        cls,
        signal_timestamp: datetime,
        trade_risk_pct: float,
        daily_loss_pct: float,
        cluster_exposure_pct: float,
        capital: float = 100000.0,
        session=None
    ) -> Dict[str, Any]:
        now = datetime.now(timezone.utc)
        
        # 1. Kill Switch (DB-persistent)
        freeze_info = cls._get_active_freeze(session, "GLOBAL")
        kill_switch_ok = freeze_info is None
        
        # 2. Stale Signal Detection (rejects future signals too)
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
        
        # Verdict
        all_checks = [kill_switch_ok, stale_signal_ok, max_loss_trade_ok, max_loss_day_ok, correlated_exposure_ok]
        verdict = "APPROVED" if all(all_checks) else "REJECTED"
        
        rejection_reason = None
        if not kill_switch_ok:
            rejection_reason = f"KILL_SWITCH_ACTIVE: {freeze_info['reason']}"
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
