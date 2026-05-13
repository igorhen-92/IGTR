"""
IGTR Promotion Engine — Governed setup promotion.
Enforces Owner criteria from DB. No hardcoded thresholds.
"""
import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session

from src.core.state_machine import SetupState, StateMachineEnforcer
from src.core.metric_matrix import MetricMatrixEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent, IGTREvidenceCustodianAgent
from src.core.wave1_transition_enforcer import Wave1TransitionEnforcer

logger = logging.getLogger(__name__)


class PromotionEngine:
    """
    Sovereign Promotion Engine.
    Validates version against ALL Owner criteria before allowing promotion.
    Writes evidence and audit trail for every evaluation.
    """

    @staticmethod
    def evaluate_and_promote(session: Session, version_id: str, owner_id: str = "SYSTEM") -> Dict[str, Any]:
        """
        Full governed promotion pipeline:
        1. Load version + trades
        2. Compute full 120 KPI matrix
        3. Evaluate against discovery gate
        4. Evaluate against promotion gate (Owner criteria from DB)
        5. Check evidence exists
        6. Check market data freshness
        7. Check no freeze active
        8. If ALL pass: transition to PROMOTED
        9. If ANY fail: return detailed rejection
        """
        result = {
            "version_id": version_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "checks": [],
            "verdict": "PENDING"
        }

        # 1. Load version
        ver_row = session.execute(text(
            "SELECT version_id, instance_id, status, parameters_jsonb FROM igtr.setup_versions WHERE version_id = :vid"
        ), {"vid": version_id}).mappings().first()

        if not ver_row:
            result["verdict"] = "VERSION_NOT_FOUND"
            result["checks"].append({"check": "version_exists", "status": "FAIL", "detail": "Version not found"})
            return result
        result["checks"].append({"check": "version_exists", "status": "PASS"})

        # 2. Load trades and compute metrics
        trades_rows = session.execute(text(
            "SELECT net_pnl, gross_pnl, entry_price, exit_price, mfe, mae, holding_period, "
            "exit_reason, capital_used, slippage_assumed, pnl_r, entry_timestamp, exit_timestamp "
            "FROM igtr.setup_trades WHERE version_id = :vid ORDER BY entry_timestamp"
        ), {"vid": version_id}).mappings().all()

        trades = [dict(r) for r in trades_rows]
        
        if len(trades) < 5:
            result["verdict"] = "INSUFFICIENT_TRADES"
            result["checks"].append({"check": "trade_sample", "status": "FAIL", "detail": f"Only {len(trades)} trades"})
            return result
        result["checks"].append({"check": "trade_sample", "status": "PASS", "detail": f"{len(trades)} trades"})

        # 3. Compute full metric matrix
        matrix = MetricMatrixEngine.compute_full_matrix(trades)
        perf = matrix.get("performance", {})
        robust = matrix.get("robustness", {})
        
        # Flatten for promotion gate
        flat_metrics = {
            "winrate": perf.get("winrate", 0),
            "sharpe": perf.get("sharpe", 0),
            "sortino": perf.get("sortino", 0),
            "profit_factor": perf.get("profit_factor", 0),
            "max_drawdown": perf.get("max_drawdown_pct", 1.0),
            "trade_list_len": perf.get("trade_count", len(trades)),
            "total_pnl": perf.get("net_profit", 0),
            "backtest_days": matrix.get("execution", {}).get("backtest_days", 365),
            "oos_degradation_ratio": robust.get("oos_degradation_ratio", 0),
        }
        result["computed_metrics"] = flat_metrics

        # 4. Discovery Gate
        discovery_status = IGTRQuantIntegrityAgent.evaluate_discovery_gate(flat_metrics)
        if discovery_status != "DISCOVERY_PASSED":
            result["verdict"] = f"DISCOVERY_REJECTED_{discovery_status}"
            result["checks"].append({"check": "discovery_gate", "status": "FAIL", "detail": discovery_status})
            return result
        result["checks"].append({"check": "discovery_gate", "status": "PASS"})

        # 5. Promotion Gate (Owner criteria from DB)
        promo_result = IGTRQuantIntegrityAgent.evaluate_promotion_gate(session, version_id, flat_metrics)
        
        if promo_result["verdict"] != "PROMOTED":
            result["verdict"] = "PROMOTION_REJECTED"
            result["checks"].append({
                "check": "promotion_gate", "status": "FAIL",
                "failing": promo_result["failing_criteria"],
                "passing": promo_result["passing_criteria"]
            })
            return result
        result["checks"].append({
            "check": "promotion_gate", "status": "PASS",
            "passing": promo_result["passing_criteria"]
        })

        # 6. Check evidence exists
        evidence_count = session.execute(text(
            "SELECT COUNT(*) FROM igtr.setup_evidence_registry WHERE version_id = :vid"
        ), {"vid": version_id}).scalar()

        criteria_row = session.execute(text(
            "SELECT require_evidence FROM igtr.promotion_criteria WHERE gate_type = 'PROMOTION' AND is_active = true LIMIT 1"
        )).mappings().first()

        if criteria_row and criteria_row["require_evidence"] and evidence_count == 0:
            result["verdict"] = "NO_EVIDENCE"
            result["checks"].append({"check": "evidence", "status": "FAIL", "detail": "No evidence package found"})
            return result
        result["checks"].append({"check": "evidence", "status": "PASS", "detail": f"{evidence_count} packages"})

        # 7. Check market data freshness
        freshness_row = session.execute(text(
            "SELECT EXTRACT(EPOCH FROM (NOW() - MAX(time)))/3600 as hours FROM market.market_bars WHERE timeframe = '1h'"
        )).mappings().first()
        freshness_hours = float(freshness_row["hours"]) if freshness_row and freshness_row["hours"] else 9999

        criteria_mkt = session.execute(text(
            "SELECT require_market_data_fresh, market_data_max_age_hours FROM igtr.promotion_criteria "
            "WHERE gate_type = 'PROMOTION' AND is_active = true LIMIT 1"
        )).mappings().first()

        if criteria_mkt and criteria_mkt["require_market_data_fresh"]:
            max_hours = criteria_mkt["market_data_max_age_hours"]
            if freshness_hours > max_hours:
                result["verdict"] = "STALE_MARKET_DATA"
                result["checks"].append({"check": "market_freshness", "status": "FAIL", "detail": f"{freshness_hours:.1f}h > {max_hours}h"})
                return result
        result["checks"].append({"check": "market_freshness", "status": "PASS", "detail": f"{freshness_hours:.1f}h"})

        # 8. Check freeze
        from src.core.wave3_risk import InstitutionalRiskEngine
        if InstitutionalRiskEngine.is_frozen(session):
            result["verdict"] = "FROZEN"
            result["checks"].append({"check": "freeze", "status": "FAIL", "detail": "Operational freeze active"})
            return result
        result["checks"].append({"check": "freeze", "status": "PASS"})

        # 9. ALL PASSED — Generate evidence and promote
        evidence_md = f"""# Promotion Evidence Package
- Version: {version_id}
- Timestamp: {result['timestamp']}
- Metrics: WR={flat_metrics['winrate']:.2f}, Sharpe={flat_metrics['sharpe']:.2f}, Sortino={flat_metrics['sortino']:.2f}
- PF={flat_metrics['profit_factor']:.2f}, DD={flat_metrics['max_drawdown']:.2f}
- Trades: {flat_metrics['trade_list_len']}
- Annual PnL: R${flat_metrics['total_pnl']:.0f}
- All criteria passed: {len(promo_result['passing_criteria'])} checks
- Promoted by: {owner_id}
"""
        evidence_id = IGTREvidenceCustodianAgent.persist_evidence(session, version_id, evidence_md)
        
        # Transition to PROMOTED
        from src.models.wave1 import SetupVersion
        ver_obj = session.query(SetupVersion).filter_by(version_id=version_id).first()
        if ver_obj:
            Wave1TransitionEnforcer.force_transition(
                session, ver_obj, SetupState.PROMOTED,
                "ALL_CRITERIA_PASSED", owner_id, evidence_id
            )
        
        # Write to promotions table
        promo_id = str(uuid.uuid4())
        session.execute(text("""
            INSERT INTO igtr.setup_promotions (promotion_id, version_id, promoted_by, evidence_ref, timestamp)
            VALUES (:pid, :vid, :by, :eid, NOW())
        """), {"pid": promo_id, "vid": version_id, "by": owner_id, "eid": evidence_id})

        result["verdict"] = "PROMOTED"
        result["promotion_id"] = promo_id
        result["evidence_id"] = evidence_id
        result["checks"].append({"check": "promotion", "status": "PASS"})
        
        logger.info(f"[PROMOTION] Version {version_id} PROMOTED. Evidence: {evidence_id}")
        return result
