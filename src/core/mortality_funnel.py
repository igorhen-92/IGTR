"""
IGTR Setup Mortality Funnel — Tracks variant survival across the pipeline.
"""
import logging
from typing import Dict, Any, List
from datetime import datetime, timezone
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class MortalityFunnelEngine:
    """
    Computes the setup mortality funnel from sovereign DB.
    Shows how many variants survive each pipeline stage.
    """

    @staticmethod
    def compute_funnel(session: Session, product_id: str = None) -> Dict[str, Any]:
        """
        Computes the full mortality funnel.
        Returns structured dict with counts at each stage.
        """
        base_filter = ""
        params = {}
        if product_id:
            base_filter = "AND si.type_id IN (SELECT type_id FROM igtr.setup_types WHERE product_id = :pid)"
            params["pid"] = product_id

        # Stage counts from setup_versions status
        stages = {}
        status_counts = session.execute(text(f"""
            SELECT sv.status, COUNT(*) as cnt
            FROM igtr.setup_versions sv
            JOIN igtr.setup_instances si ON sv.instance_id = si.instance_id
            WHERE sv.deleted_at IS NULL {base_filter}
            GROUP BY sv.status
        """), params).mappings().all()

        status_map = {r["status"]: int(r["cnt"]) for r in status_counts}

        # Build funnel
        stages["versions_created"] = sum(status_map.values())
        stages["queued"] = status_map.get("QUEUED", 0)
        stages["mutating"] = status_map.get("MUTATING", 0)
        stages["backtesting"] = status_map.get("BACKTESTING", 0)
        stages["validating"] = status_map.get("VALIDATING", 0)
        stages["discovery_passed"] = status_map.get("DISCOVERY_PASSED", 0)
        stages["ai_review"] = status_map.get("AI_REVIEW", 0)
        stages["human_review"] = status_map.get("HUMAN_REVIEW", 0)
        stages["promotion_evaluating"] = status_map.get("PROMOTION_EVALUATING", 0)
        stages["ready_for_promotion"] = status_map.get("READY_FOR_PROMOTION", 0)
        stages["promoted"] = status_map.get("PROMOTED", 0)
        stages["rejected"] = status_map.get("REJECTED", 0)
        stages["frozen"] = status_map.get("FROZEN", 0)
        stages["archived"] = status_map.get("ARCHIVED", 0)

        # Experiment stats
        exp_stats = session.execute(text("""
            SELECT result_status, COUNT(*) as cnt
            FROM igtr.setup_experiments
            GROUP BY result_status
        """)).mappings().all()
        experiment_map = {r["result_status"]: int(r["cnt"]) for r in exp_stats}

        stages["experiments_total"] = sum(experiment_map.values())
        stages["experiments_running"] = experiment_map.get("RUNNING", 0)
        stages["experiments_rejected"] = experiment_map.get("REJECTED", 0)
        stages["experiments_completed"] = experiment_map.get("COMPLETED", 0)

        # Job stats
        job_stats = session.execute(text("""
            SELECT status, COUNT(*) as cnt
            FROM igtr.setup_mutation_jobs
            GROUP BY status
        """)).mappings().all()
        job_map = {r["status"]: int(r["cnt"]) for r in job_stats}
        stages["jobs_total"] = sum(job_map.values())
        stages["jobs_completed"] = job_map.get("COMPLETED", 0) + job_map.get("completed", 0)
        stages["jobs_failed"] = job_map.get("FAILED", 0) + job_map.get("dead_letter", 0)

        # Trade stats
        trade_count = session.execute(text("SELECT COUNT(*) FROM igtr.setup_trades")).scalar() or 0
        stages["trades_generated"] = int(trade_count)

        # Evidence stats
        evidence_count = session.execute(text("SELECT COUNT(*) FROM igtr.setup_evidence_registry")).scalar() or 0
        stages["evidence_packages"] = int(evidence_count)

        # Promotion stats
        promo_count = session.execute(text("SELECT COUNT(*) FROM igtr.setup_promotions")).scalar() or 0
        stages["promotions"] = int(promo_count)

        # Death reasons from state transitions
        death_reasons = session.execute(text("""
            SELECT reason, COUNT(*) as cnt
            FROM igtr.setup_state_transitions
            WHERE new_state = 'REJECTED'
            GROUP BY reason
            ORDER BY cnt DESC
            LIMIT 10
        """)).mappings().all()

        # Cuts by asset
        asset_cuts = session.execute(text("""
            SELECT sp.ticker_base, COUNT(sv.version_id) as total,
                   SUM(CASE WHEN sv.status = 'REJECTED' THEN 1 ELSE 0 END) as rejected,
                   SUM(CASE WHEN sv.status = 'PROMOTED' THEN 1 ELSE 0 END) as promoted
            FROM igtr.setup_versions sv
            JOIN igtr.setup_instances si ON sv.instance_id = si.instance_id
            JOIN igtr.setup_types st ON si.type_id = st.type_id
            JOIN igtr.setup_products sp ON st.product_id = sp.product_id
            WHERE sv.deleted_at IS NULL
            GROUP BY sp.ticker_base
            ORDER BY total DESC
        """)).mappings().all()

        return {
            "funnel": stages,
            "death_reasons": [{"reason": r["reason"], "count": int(r["cnt"])} for r in death_reasons],
            "by_asset": [dict(r) for r in asset_cuts],
            "computed_at": datetime.now(timezone.utc).isoformat(),
            "survival_rate": round(promo_count / max(stages["versions_created"], 1) * 100, 2),
        }
