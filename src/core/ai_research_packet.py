"""
IGTR AI Research Packet Builder V2 — Sovereign.
Assembles the full 22-field research packet for the LLM.
Replaces the 2-line prompt with institutional-grade context.
"""
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class AIResearchPacketBuilder:
    """Builds the complete research packet for AI mutation hypothesis."""
    
    PROMPT_VERSION = "v2.0.SOVEREIGN"
    
    SYSTEM_PROMPT = (
        "You are a Senior Quantitative Researcher in the IGTR Institutional Pipeline. "
        "You analyze trading strategy performance data and propose targeted parameter mutations. "
        "\n\nRULES:\n"
        "1. You MUST propose values strictly within the given BOUNDS and STEP sizes.\n"
        "2. You MUST NOT repeat failed hypotheses listed in the context.\n"
        "3. You MUST NOT propose parameters in dead zones.\n"
        "4. You MUST output raw JSON without markdown formatting.\n"
        "5. You MUST target specific weak metrics for improvement.\n"
        "6. Your diagnosis must reference concrete data from the research packet.\n"
        "\n\nOUTPUT JSON SCHEMA (mandatory):\n"
        "{\n"
        '  "decision": "MUTATE|DISCARD|INVESTIGATE",\n'
        '  "diagnosis": "string: what the data shows",\n'
        '  "strengths": ["string"],\n'
        '  "failure_causes": ["string"],\n'
        '  "inefficiencies": ["string"],\n'
        '  "proposed_mutation": {"param_name": float},\n'
        '  "expected_improvement": "string",\n'
        '  "target_metric": "string: which metric to improve",\n'
        '  "target_regime": "string: which regime benefits most",\n'
        '  "discard_criteria": "string or null",\n'
        '  "do_not_repeat": ["string: parameter combos to avoid"],\n'
        '  "confidence": float_0_to_1,\n'
        '  "evidence_required": ["string: what to validate"]\n'
        "}"
    )

    @staticmethod
    def build_packet(session: Session, version_id: str, instance_id: str, 
                     current_metrics: dict, task: str = "EXPLORE") -> dict:
        """
        Assembles the 22-field research packet from sovereign DB.
        Returns dict ready to be JSON-serialized as user prompt.
        """
        packet = {}
        
        # 1. Experiment Context
        budget_row = session.execute(text(
            "SELECT mutation_budget, compute_budget FROM igtr.setup_search_policies "
            "WHERE instance_id = :iid ORDER BY created_at DESC LIMIT 1"
        ), {"iid": instance_id}).mappings().first()
        
        jobs_used = session.execute(text(
            "SELECT COUNT(*) FROM igtr.setup_mutation_jobs WHERE target_instance_id = :iid"
        ), {"iid": instance_id}).scalar() or 0
        
        packet["experiment_context"] = {
            "phase": task,
            "budget_total": budget_row["mutation_budget"] if budget_row else 50,
            "budget_used": jobs_used,
            "budget_remaining": (budget_row["mutation_budget"] if budget_row else 50) - jobs_used,
        }
        
        # 2. Setup Identity
        identity_row = session.execute(text("""
            SELECT sv.version_id, si.instance_id, st.logical_name, sp.ticker_base
            FROM igtr.setup_versions sv
            JOIN igtr.setup_instances si ON sv.instance_id = si.instance_id
            JOIN igtr.setup_types st ON si.type_id = st.type_id
            JOIN igtr.setup_products sp ON st.product_id = sp.product_id
            WHERE sv.version_id = :vid
        """), {"vid": version_id}).mappings().first()
        
        packet["setup_identity"] = dict(identity_row) if identity_row else {"version_id": version_id}
        
        # 3. Parent/Child Lineage
        lineage_rows = session.execute(text("""
            SELECT l.parent_version_id, l.child_version_id, l.mutation_reason, l.generation_depth,
                   pv.parameters_jsonb as parent_params
            FROM igtr.setup_lineage l
            LEFT JOIN igtr.setup_versions pv ON l.parent_version_id = pv.version_id
            WHERE l.child_version_id = :vid OR l.parent_version_id = :vid
            ORDER BY l.generation_depth
        """), {"vid": version_id}).mappings().all()
        
        packet["parent_child_lineage"] = {
            "lineage_depth": len(lineage_rows),
            "mutations": [dict(r) for r in lineage_rows]
        }
        
        # 4. Market Data Context
        market_row = session.execute(text("""
            SELECT COUNT(*) as total_bars,
                   MIN(time) as date_start, MAX(time) as date_end,
                   EXTRACT(EPOCH FROM (NOW() - MAX(time)))/3600 as freshness_hours
            FROM market.market_bars
            WHERE timeframe = '1h'
        """)).mappings().first()
        
        packet["market_data_context"] = {
            "freshness_hours": round(float(market_row["freshness_hours"] or 9999), 1),
            "total_bars": int(market_row["total_bars"] or 0),
            "date_range_start": str(market_row["date_start"] or ""),
            "date_range_end": str(market_row["date_end"] or ""),
            "coverage_pct": min(100.0, round(float(market_row["total_bars"] or 0) / 5000 * 100, 1))
        }
        
        # 5. Regime Context
        regime_row = session.execute(text("""
            SELECT volatility_regime, trend_regime
            FROM igtr.setup_regime_snapshots
            ORDER BY timestamp DESC LIMIT 1
        """)).mappings().first()
        
        packet["regime_context"] = {
            "current_volatility": regime_row["volatility_regime"] if regime_row else "UNKNOWN",
            "current_trend": regime_row["trend_regime"] if regime_row else "UNKNOWN",
        }
        
        # 6. Parameter Context (current params + bounds)
        ver_row = session.execute(text(
            "SELECT parameters_jsonb FROM igtr.setup_versions WHERE version_id = :vid"
        ), {"vid": version_id}).mappings().first()
        
        bounds_rows = session.execute(text(
            "SELECT parameter_name, min_value, max_value, step_size FROM igtr.setup_parameter_bounds "
            "WHERE instance_id = :iid AND is_active = true"
        ), {"iid": instance_id}).mappings().all()
        
        packet["parameter_context"] = {
            "current_params": ver_row["parameters_jsonb"] if ver_row else {},
            "bounds": {r["parameter_name"]: {"min": r["min_value"], "max": r["max_value"], "step": r["step_size"]} for r in bounds_rows}
        }
        
        # 7. Trade List Summary
        trade_stats = session.execute(text("""
            SELECT COUNT(*) as total, 
                   SUM(CASE WHEN net_pnl > 0 THEN 1 ELSE 0 END) as wins,
                   SUM(CASE WHEN net_pnl <= 0 THEN 1 ELSE 0 END) as losses,
                   MIN(entry_timestamp) as first_trade,
                   MAX(exit_timestamp) as last_trade
            FROM igtr.setup_trades WHERE version_id = :vid
        """), {"vid": version_id}).mappings().first()
        
        packet["trade_list_summary"] = {
            "total_trades": int(trade_stats["total"] or 0),
            "winning_trades": int(trade_stats["wins"] or 0),
            "losing_trades": int(trade_stats["losses"] or 0),
            "date_range": f"{trade_stats['first_trade']} to {trade_stats['last_trade']}"
        }
        
        # 8. Primary Metrics
        packet["primary_metrics"] = {
            k: round(v, 4) if isinstance(v, float) else v
            for k, v in current_metrics.items()
            if k in ["winrate", "sharpe", "sortino", "profit_factor", "max_drawdown", "calmar", "mean_pnl", "expectancy"]
        }
        
        # 9. Extended Metrics Summary (top deviations from ideal)
        packet["extended_metrics_summary"] = {
            k: round(v, 4) if isinstance(v, float) else v
            for k, v in current_metrics.items()
        }
        
        # 10. Weak Metrics (below threshold)
        weak = []
        thresholds = {"winrate": 0.60, "sharpe": 1.5, "sortino": 1.0, "profit_factor": 1.5}
        for metric, threshold in thresholds.items():
            val = current_metrics.get(metric, 0)
            if val < threshold:
                weak.append({"metric": metric, "value": round(val, 4), "threshold": threshold, "gap": round(threshold - val, 4)})
        packet["weak_metrics"] = weak
        
        # 11. Strength Metrics (above threshold)
        strong = []
        for metric, threshold in thresholds.items():
            val = current_metrics.get(metric, 0)
            if val >= threshold:
                strong.append({"metric": metric, "value": round(val, 4), "threshold": threshold})
        packet["strength_metrics"] = strong
        
        # 12. Failure Patterns
        packet["failure_patterns"] = []  # TODO: Populate from regime-decomposed trades
        
        # 13-15. Tested/Passed/Failed Hypotheses
        hypo_rows = session.execute(text("""
            SELECT experiment_id, hypothesis_rationale, parameter_delta, result_status
            FROM igtr.setup_experiments
            WHERE parent_version_id = :vid
            ORDER BY created_at DESC LIMIT 20
        """), {"vid": version_id}).mappings().all()
        
        tested = [{"id": str(r["experiment_id"]), "rationale": r["hypothesis_rationale"], 
                    "delta": r["parameter_delta"], "status": r["result_status"]} for r in hypo_rows]
        packet["tested_hypotheses"] = tested
        packet["passed_hypotheses"] = [h for h in tested if h["status"] in ["RUNNING", "COMPLETED"]]
        packet["failed_hypotheses"] = [h for h in tested if h["status"] in ["REJECTED", "FAILED"]]
        
        # 16. Dead Zones
        dz_rows = session.execute(text(
            "SELECT zone_id, toxic_parameters, primary_failure_reason, created_at FROM igtr.dead_zone_registry LIMIT 20"
        )).mappings().all()
        packet["dead_zones"] = [dict(r) for r in dz_rows]
        
        # 17. OOS/WFA Status
        val_row = session.execute(text("""
            SELECT validation_type, in_sample_sharpe, out_of_sample_sharpe, degradation_ratio,
                   quality_score, decay_classification, stability_score
            FROM igtr.setup_validation_metrics
            WHERE experiment_id IN (SELECT experiment_id FROM igtr.setup_experiments WHERE parent_version_id = :vid)
            ORDER BY created_at DESC LIMIT 1
        """), {"vid": version_id}).mappings().first()
        
        packet["oos_wfa_status"] = dict(val_row) if val_row else {"status": "NO_OOS_DATA"}
        
        # 18. Portfolio/Cluster Risk
        cluster_row = session.execute(text(
            "SELECT cluster_name, member_count, dominant_factors FROM igtr.setup_clusters ORDER BY created_at DESC LIMIT 5"
        )).mappings().all()
        packet["portfolio_cluster_risk"] = {"clusters": [dict(r) for r in cluster_row]}
        
        # 19. Promotion Criteria (Owner thresholds)
        criteria_row = session.execute(text(
            "SELECT min_winrate, min_sharpe, min_sortino, min_pnl_annual_brl, min_profit_factor, max_drawdown_pct "
            "FROM igtr.promotion_criteria WHERE gate_type = 'PROMOTION' AND is_active = true LIMIT 1"
        )).mappings().first()
        packet["promotion_criteria"] = dict(criteria_row) if criteria_row else {}
        
        # 20. Meta Memory
        mem_rows = session.execute(text("""
            SELECT memory_type, parameter_context, failure_reason
            FROM igtr.ai_meta_memory
            WHERE instance_id = :iid
            ORDER BY created_at DESC LIMIT 10
        """), {"iid": instance_id}).mappings().all()
        packet["meta_memory"] = [dict(r) for r in mem_rows]
        
        # 21. Requested Task
        packet["requested_task"] = task
        
        # 22. Constraints
        packet["constraints"] = {
            "budget_remaining": packet["experiment_context"]["budget_remaining"],
            "bounds": packet["parameter_context"]["bounds"],
            "dead_zone_count": len(packet["dead_zones"]),
            "failed_hypothesis_count": len(packet["failed_hypotheses"]),
            "prohibitions": ["Do not repeat failed mutations", "Do not enter dead zones", "Do not ignore bounds"]
        }
        
        return packet

    @staticmethod
    def build_user_prompt(packet: dict) -> str:
        """Converts research packet to user prompt string."""
        # Serialize with custom handler for non-serializable types
        def default_handler(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            return str(obj)
        return json.dumps(packet, indent=2, default=default_handler, ensure_ascii=False)
