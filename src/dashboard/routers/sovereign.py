"""
IGTR Sovereign Dashboard Router — W1-W4 Governance Endpoints.
Wires the institutional schema (igtr.*) to the dashboard API.
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from datetime import datetime, timezone
import hashlib
import logging

from src.core.database_manager import SovereignDatabaseManager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v5/sovereign", tags=["Sovereign Governance"])


# ==========================================
# FREEZE GOVERNANCE
# ==========================================

@router.get("/freeze_status")
def get_freeze_status():
    """Returns all active operational freezes."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT freeze_id, freeze_scope, freeze_reason, freeze_severity,
                       freeze_origin, target_id, is_active, freeze_expiration,
                       owner_id, evidence_ref, created_at
                FROM igtr.operational_freezes
                WHERE is_active = true
                ORDER BY created_at DESC
            """)).fetchall()
            
            freezes = []
            for r in rows:
                freezes.append({
                    "freeze_id": r[0], "scope": r[1], "reason": r[2],
                    "severity": r[3], "origin": r[4], "target_id": r[5],
                    "is_active": r[6], "expiration": str(r[7]) if r[7] else None,
                    "owner": r[8], "evidence_ref": r[9],
                    "created_at": str(r[10])
                })
            return {"status": "OK", "is_frozen": len(freezes) > 0, "freezes": freezes}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


@router.post("/freeze/activate")
async def activate_freeze(request: Request):
    """Activates an operational freeze. Persists in DB."""
    try:
        body = await request.json()
        from src.core.wave3_risk import InstitutionalRiskEngine
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            freeze_id = InstitutionalRiskEngine.activate_kill_switch(
                session=session,
                reason=body.get("reason", "Manual freeze via dashboard"),
                owner=body.get("owner", "DASHBOARD_OPERATOR"),
                scope=body.get("scope", "GLOBAL"),
                severity=body.get("severity", "CRITICAL"),
                evidence_ref=body.get("evidence_ref")
            )
            session.commit()
            return {"status": "FROZEN", "freeze_id": freeze_id}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


@router.post("/freeze/deactivate")
async def deactivate_freeze(request: Request):
    """Deactivates operational freeze. Requires owner."""
    try:
        body = await request.json()
        from src.core.wave3_risk import InstitutionalRiskEngine
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            count = InstitutionalRiskEngine.deactivate_kill_switch(
                session=session,
                scope=body.get("scope", "GLOBAL"),
                deactivated_by=body.get("owner", "DASHBOARD_OPERATOR")
            )
            session.commit()
            return {"status": "UNFROZEN", "deactivated_count": count}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# EXECUTION SIGNALS (W3)
# ==========================================

@router.get("/execution/signals")
def get_execution_signals():
    """Returns recent execution signals from the sovereign pipeline."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT signal_id, source, instrument_ticker, direction, signal_type,
                       status, signal_hash, signal_timestamp, created_at
                FROM igtr.execution_signals
                ORDER BY created_at DESC LIMIT 50
            """)).fetchall()
            data = [{"signal_id": r[0], "source": r[1], "ticker": r[2], "direction": r[3],
                      "type": r[4], "status": r[5], "hash": r[6][:16],
                      "signal_ts": str(r[7]), "created": str(r[8])} for r in rows]
            return {"status": "OK", "data": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# CAPITAL GOVERNANCE (W4)
# ==========================================

@router.get("/capital")
def get_capital_status():
    """Returns capital allocations and heat status."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT allocation_id, bucket_name, total_allocated, current_exposure,
                       max_exposure_pct, heat_score, status
                FROM igtr.capital_allocations
                ORDER BY bucket_name
            """)).fetchall()
            data = [{"id": r[0], "bucket": r[1], "allocated": r[2], "exposure": r[3],
                      "max_pct": r[4], "heat": r[5], "status": r[6]} for r in rows]
            return {"status": "OK", "data": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# INCIDENTS (W4)
# ==========================================

@router.get("/incidents")
def get_incidents():
    """Returns operational incidents."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT incident_id, severity, category, description, status, created_at
                FROM igtr.operational_incidents
                ORDER BY created_at DESC LIMIT 50
            """)).fetchall()
            data = [{"id": r[0], "severity": r[1], "category": r[2], "description": r[3],
                      "status": r[4], "created": str(r[5])} for r in rows]
            return {"status": "OK", "data": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# MUTATION QUEUE (W1)
# ==========================================

@router.get("/queue")
def get_mutation_queue():
    """Returns W1 mutation job queue status."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT job_id, instance_id, correlation_id, status, priority,
                       retry_count, locked_by, created_at
                FROM igtr.setup_mutation_jobs
                WHERE deleted_at IS NULL
                ORDER BY created_at DESC LIMIT 50
            """)).fetchall()
            data = [{"job_id": r[0], "instance_id": r[1], "correlation_id": r[2],
                      "status": r[3], "priority": r[4], "retries": r[5],
                      "locked_by": r[6], "created": str(r[7])} for r in rows]
            return {"status": "OK", "data": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# RECONCILIATION (W4)
# ==========================================

@router.get("/reconciliation")
def get_reconciliation():
    """Returns reconciliation log entries."""
    try:
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            rows = session.execute(text("""
                SELECT recon_id, recon_type, signal_id, status, drift_pct, checked_at
                FROM igtr.reconciliation_logs
                ORDER BY checked_at DESC LIMIT 50
            """)).fetchall()
            data = [{"id": r[0], "type": r[1], "signal_id": r[2], "status": r[3],
                      "drift": r[4], "checked": str(r[5])} for r in rows]
            return {"status": "OK", "data": data}
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})


# ==========================================
# TRADINGVIEW WEBHOOK (PAPER ONLY)
# ==========================================

@router.post("/tradingview/signal")
async def tradingview_signal(request: Request):
    """
    TradingView Signal Receiver.
    - Auth via X-TV-Secret header
    - Replay/dedup protection via SHA-256
    - Freeze-aware (blocks during operational freeze)
    - Risk Engine integration
    - PAPER MODE ONLY — no real broker
    """
    import os
    
    # 1. Auth
    expected_secret = os.environ.get("TV_WEBHOOK_SECRET", "igtr_tv_secret_v5")
    received_secret = request.headers.get("X-TV-Secret", "")
    if received_secret != expected_secret:
        return JSONResponse(status_code=401, content={"status": "AUTH_FAILED"})
    
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"status": "MALFORMED_PAYLOAD"})
    
    # 2. Required fields
    required = ["ticker", "direction", "signal_type"]
    for field in required:
        if field not in body:
            return JSONResponse(status_code=400, content={"status": "MISSING_FIELD", "field": field})
    
    # 3. Process through sovereign execution pipeline
    try:
        from src.core.wave3_execution import ExecutionGovernanceLayer
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            result = ExecutionGovernanceLayer.process_signal(
                session=session,
                source="TRADINGVIEW",
                ticker=body["ticker"],
                direction=body["direction"],
                signal_type=body["signal_type"],
                signal_timestamp=datetime.now(timezone.utc),
                intended_price=body.get("price", 0.0),
                quantity=body.get("quantity", 100),
                trade_risk_pct=body.get("risk_pct", 0.01),
                daily_loss_pct=body.get("daily_loss_pct", 0.02),
                cluster_exposure_pct=body.get("cluster_pct", 0.10),
                broker_adapter="PAPER",  # HARD BLOCK: Paper only
                raw_payload=body
            )
            session.commit()
            return {"status": "OK", "result": result}
    except Exception as e:
        logger.error(f"[TV SIGNAL] Error: {e}")
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})
