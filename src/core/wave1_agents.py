import logging
from sqlalchemy.orm import Session
from src.models.wave1 import SetupMetricSnapshot, SetupEvidenceRegistry, SetupVersion
from src.core.wave1_orchestrator import Wave1EventBus

logger = logging.getLogger(__name__)

class IGTRDevelopmentGatekeeperAgent:
    """Bloqueia implementação sem teste, evidência e deploy validado."""
    @staticmethod
    def block_if_no_evidence(task_completed: bool, deploy_live: bool):
        if not task_completed or not deploy_live:
            raise RuntimeError("[GATEKEEPER] Bloqueado! Não há Evidência viva ou Deploy não está LIVE.")
        return True

class IGTRRenderRealityAgent:
    """Garante que nada seja aceito apenas localmente."""
    @staticmethod
    def audit_reality(deploy_id: str, status: str):
        if status.lower() != "live":
            raise RuntimeError(f"[RENDER REALITY] Deploy {deploy_id} não está LIVE. Status: {status}")
        return True

class IGTRQuantIntegrityAgent:
    """Guardia do anti-overfit. Valida métricas a partir da Trade List Real."""
    @staticmethod
    def validate_real_trades(session: Session, run_id: str, trades: list[dict], owner: str):
        if not trades or len(trades) < 5:
            raise RuntimeError(f"[QUANT INTEGRITY] Bloqueado! Amostra insuficiente: {len(trades)} trades reais.")
        
        # Calculates Metrics
        import numpy as np
        pnl_array = np.array([t["net_pnl"] for t in trades])
        wins = len(pnl_array[pnl_array > 0])
        winrate = wins / len(trades)
        
        gross_profit = pnl_array[pnl_array > 0].sum() if wins > 0 else 0
        gross_loss = abs(pnl_array[pnl_array < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss != 0 else float('inf')
        
        mean_pnl = np.mean(pnl_array)
        std_pnl = np.std(pnl_array)
        sharpe = (mean_pnl / std_pnl) if std_pnl != 0 else 0
        
        metrics = {
            "trade_list_len": len(trades),
            "winrate": winrate,
            "profit_factor": profit_factor,
            "sharpe": sharpe * np.sqrt(252), # Annualized roughly (if 1D)
            "mean_pnl": mean_pnl
        }
        
        # Save metrics to snapshot
        for k, v in metrics.items():
            snap = SetupMetricSnapshot(
                run_id=run_id,
                metric_name=k,
                metric_value=float(v),
                source_of_truth_hash="REAL_TRADE_LIST_B3"
            )
            session.add(snap)
            
        return metrics

    @staticmethod
    def evaluate_discovery_gate(metrics: dict, session=None, instance_id=None, proposed_delta=None) -> str:
        """
        [DISCOVERY GATE] Minimum thresholds for continued exploration.
        Uses hardcoded minimums. NOT the Owner promotion criteria.
        Returns status string for state machine.
        """
        wr = metrics.get("winrate", 0)
        sharpe = metrics.get("sharpe", 0)
        dd = metrics.get("max_drawdown", 1.0)
        
        status = "DISCOVERY_PASSED"
        reason = ""

        if dd > 0.50:
            status = "ROBUSTNESS_REJECTED"
            reason = f"Unacceptable Drawdown {dd}"
        else:
            decay = metrics.get("decay_classification", "UNKNOWN")
            temporal_score = metrics.get("temporal_score", 0.0)
            
            if decay in ["COLLAPSED", "FRAGILE"]:
                status = "REJECTED"
                reason = f"OOS Failed. Decay: {decay}, Temporal Score: {temporal_score}"
            elif sharpe > 3.0 and decay == "UNKNOWN":
                status = "OVERFIT_RISK"
                reason = f"Sharpe {sharpe} suspiciously high, without OOS proof"
            elif wr < 0.40 or temporal_score < 0.3:
                status = "REJECTED"
                reason = f"Poor metrics: WR {wr}, Temporal Score {temporal_score}"
            
            is_redundant = metrics.get("is_redundant", False)
            if is_redundant and status not in ["REJECTED", "ROBUSTNESS_REJECTED", "OVERFIT_RISK"]:
                status = "SYSTEMIC_RISK"
                reason = f"Synthetic Concentration: Overlap > 0.70 with setup {metrics.get('correlated_with')}"

            is_dead_zone = metrics.get("is_dead_zone", False)
            if is_dead_zone:
                status = "TOXIC_REGION"
                reason = f"Blocked by Dead Zone: {metrics.get('matched_signature')} ({metrics.get('dead_zone_reason')})"
                
            # Scientific Leaderboard Score
            if status == "DISCOVERY_PASSED":
                import math
                is_sharpe = metrics.get("in_sample_sharpe", sharpe)
                oos_sharpe = metrics.get("out_of_sample_sharpe", sharpe)
                decay = metrics.get("degradation_ratio", 1.0)
                eff_div = metrics.get("effective_diversification", 5.0)
                cost = metrics.get("computational_cost", 10.0)
                
                temporal_robustness = min(is_sharpe, oos_sharpe) * max(0, decay)
                portfolio_contribution = temporal_robustness * (eff_div / 10.0)
                cost_penalty = 1.0 if cost <= 0 else (1.0 / (1.0 + math.log10(max(1, cost))))
                
                metrics["scientific_score"] = round(portfolio_contribution * cost_penalty, 4)

        # Meta-Learning
        if session and instance_id and proposed_delta and status in ["ROBUSTNESS_REJECTED", "REJECTED", "OVERFIT_RISK", "SYSTEMIC_RISK", "TOXIC_REGION"]:
            try:
                from src.models.wave2 import AIMetaMemory
                mem = AIMetaMemory(
                    instance_id=instance_id,
                    memory_type="FAILED_HYPOTHESIS",
                    parameter_context=proposed_delta,
                    failure_reason=reason
                )
                session.add(mem)
            except Exception:
                pass

        return status

    @staticmethod
    def evaluate_for_promotion(metrics: dict, session=None, instance_id=None, proposed_delta=None) -> str:
        """Backward-compatible alias for discovery gate."""
        return IGTRQuantIntegrityAgent.evaluate_discovery_gate(metrics, session, instance_id, proposed_delta)

    @staticmethod
    def evaluate_promotion_gate(session, version_id: str, metrics: dict, capital_base: float = 15000.0) -> dict:
        """
        [PROMOTION GATE] Evaluates version against Owner criteria from DB.
        Returns dict with verdict, passing_criteria, failing_criteria.
        Reads thresholds from igtr.promotion_criteria (not hardcoded).
        """
        from sqlalchemy import text
        import uuid
        
        # Load active promotion criteria from DB
        row = session.execute(text(
            "SELECT * FROM igtr.promotion_criteria WHERE gate_type = 'PROMOTION' AND is_active = true ORDER BY created_at DESC LIMIT 1"
        )).mappings().first()
        
        if not row:
            return {"verdict": "NO_CRITERIA", "passing_criteria": [], "failing_criteria": ["No active promotion criteria found"]}
        
        passing = []
        failing = []
        
        # Evaluate each criterion
        wr = metrics.get("winrate", 0)
        if wr >= row["min_winrate"]:
            passing.append(f"winrate {wr:.2f} >= {row['min_winrate']}")
        else:
            failing.append(f"winrate {wr:.2f} < {row['min_winrate']}")
        
        sharpe = metrics.get("sharpe", 0)
        if sharpe >= row["min_sharpe"]:
            passing.append(f"sharpe {sharpe:.2f} >= {row['min_sharpe']}")
        else:
            failing.append(f"sharpe {sharpe:.2f} < {row['min_sharpe']}")
        
        sortino = metrics.get("sortino", 0)
        if sortino >= row["min_sortino"]:
            passing.append(f"sortino {sortino:.2f} >= {row['min_sortino']}")
        else:
            failing.append(f"sortino {sortino:.2f} < {row['min_sortino']}")
        
        pf = metrics.get("profit_factor", 0)
        if pf >= row["min_profit_factor"]:
            passing.append(f"profit_factor {pf:.2f} >= {row['min_profit_factor']}")
        else:
            failing.append(f"profit_factor {pf:.2f} < {row['min_profit_factor']}")
        
        dd = metrics.get("max_drawdown", 1.0)
        if dd <= row["max_drawdown_pct"]:
            passing.append(f"max_dd {dd:.2f} <= {row['max_drawdown_pct']}")
        else:
            failing.append(f"max_dd {dd:.2f} > {row['max_drawdown_pct']}")
        
        sample = metrics.get("trade_list_len", 0)
        if sample >= row["min_sample_size"]:
            passing.append(f"sample {sample} >= {row['min_sample_size']}")
        else:
            failing.append(f"sample {sample} < {row['min_sample_size']}")
        
        # PnL annual calculation (capital compounding: base * pnl_pct)
        total_pnl = metrics.get("total_pnl", 0)
        bt_days = metrics.get("backtest_days", 365)
        annual_pnl = (total_pnl / max(bt_days, 1)) * 252  # Annualize trading days
        if annual_pnl >= row["min_pnl_annual_brl"]:
            passing.append(f"pnl_annual R${annual_pnl:,.0f} >= R${row['min_pnl_annual_brl']:,.0f}")
        else:
            failing.append(f"pnl_annual R${annual_pnl:,.0f} < R${row['min_pnl_annual_brl']:,.0f}")
        
        # OOS degradation
        if row["require_wfa"]:
            oos_deg = metrics.get("oos_degradation_ratio", 0)
            if oos_deg >= row["min_oos_degradation_ratio"]:
                passing.append(f"oos_deg {oos_deg:.2f} >= {row['min_oos_degradation_ratio']}")
            else:
                failing.append(f"oos_deg {oos_deg:.2f} < {row['min_oos_degradation_ratio']}")
        
        # Cluster risk
        if row["require_no_freeze"]:
            from src.core.wave3_risk import InstitutionalRiskEngine
            if InstitutionalRiskEngine.is_frozen(session):
                failing.append("OPERATIONAL_FREEZE active")
            else:
                passing.append("No freeze active")
        
        verdict = "PROMOTED" if len(failing) == 0 else "REJECTED"
        
        # Persist evaluation
        eval_id = str(uuid.uuid4())
        session.execute(text("""
            INSERT INTO igtr.promotion_evaluations (evaluation_id, version_id, criteria_id, verdict, evaluated_metrics, failing_criteria, passing_criteria)
            VALUES (:eid, :vid, :cid, :verdict, :metrics, :fail, :pass_c)
        """), {
            "eid": eval_id, "vid": version_id, "cid": row["criteria_id"],
            "verdict": verdict,
            "metrics": str(metrics), "fail": str(failing), "pass_c": str(passing)
        })
        
        return {"verdict": verdict, "passing_criteria": passing, "failing_criteria": failing, "evaluation_id": eval_id}

class IGTRAIAgent:
    """Consome a API da OpenAI (Live LLM) com rígida Token/Prompt Governance."""
    
    @staticmethod
    def generate_mutation_hypothesis(session, instance_id: str, current_metrics: dict, 
                                     version_id: str = None, task: str = "EXPLORE") -> dict:
        """
        [V2 SOVEREIGN] Generates mutation hypothesis using full Research Packet.
        Uses AIResearchPacketBuilder for 22-field context.
        Validates response against AIResearchDecision schema.
        """
        import os
        import json
        import hashlib
        import openai
        from src.models.wave1 import SetupLLMInferenceLog
        from src.core.ai_research_packet import AIResearchPacketBuilder
        import time

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("[LLM FATAL] OPENAI_API_KEY ausente.")

        client = openai.OpenAI(api_key=api_key)
        model_name = 'gpt-4o-mini'

        # 1. Build Research Packet (22 fields)
        if version_id:
            packet = AIResearchPacketBuilder.build_packet(session, version_id, instance_id, current_metrics, task)
        else:
            # Fallback: minimal packet
            from src.models.wave1 import SetupParameterBound
            bounds = session.query(SetupParameterBound).filter_by(instance_id=instance_id, is_active=True).all()
            packet = {
                "primary_metrics": current_metrics,
                "parameter_context": {
                    "bounds": {b.parameter_name: {"min": b.min_value, "max": b.max_value, "step": b.step_size} for b in bounds}
                },
                "requested_task": task,
                "constraints": {"bounds": {b.parameter_name: {"min": b.min_value, "max": b.max_value, "step": b.step_size} for b in bounds}}
            }

        # 2. Prompt Versioning & Hash
        prompt_version = AIResearchPacketBuilder.PROMPT_VERSION
        system_prompt = AIResearchPacketBuilder.SYSTEM_PROMPT
        user_prompt = AIResearchPacketBuilder.build_user_prompt(packet)
        
        system_hash = hashlib.sha256(system_prompt.encode()).hexdigest()
        user_hash = hashlib.sha256(user_prompt.encode()).hexdigest()

        # 3. Execute LLM Inference
        start_time = time.time()
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                if "dummy" in api_key:
                    import random
                    latency = 500
                    tokens_in = 800
                    tokens_out = 200
                    bounds_ctx = packet.get("parameter_context", {}).get("bounds", {})
                    proposed = {}
                    for param, b in bounds_ctx.items():
                        proposed[param] = float(random.randint(int(b.get("min", 5)), int(b.get("max", 50))))
                    raw_text = json.dumps({
                        "decision": "MUTATE",
                        "diagnosis": "Simulated: metrics show room for improvement in winrate",
                        "strengths": ["Positive PnL"],
                        "failure_causes": ["Low winrate"],
                        "inefficiencies": ["Stop placement too tight"],
                        "proposed_mutation": proposed,
                        "expected_improvement": "Winrate +5%",
                        "target_metric": "winrate",
                        "target_regime": "ALL",
                        "discard_criteria": None,
                        "do_not_repeat": [],
                        "confidence": 0.65,
                        "evidence_required": ["backtest", "oos_validation"]
                    })
                else:
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=0.4,
                        max_tokens=500
                    )
                    latency = int((time.time() - start_time) * 1000)
                    raw_text = response.choices[0].message.content
                    tokens_in = response.usage.prompt_tokens
                    tokens_out = response.usage.completion_tokens
                
                payload_hash = hashlib.sha256(raw_text.encode()).hexdigest()
                
                try:
                    parsed_json = json.loads(raw_text)
                except json.JSONDecodeError:
                    raise ValueError(f"LLM did not return valid JSON: {raw_text}")
                
                # 4. Validate against AIResearchDecision schema
                from src.core.sovereign_contracts import AIResearchDecision
                try:
                    validated = AIResearchDecision(**parsed_json)
                    # Extract proposed_delta for backward compatibility
                    if validated.proposed_mutation:
                        parsed_json["proposed_delta"] = validated.proposed_mutation
                        parsed_json["rationale"] = validated.diagnosis
                except Exception as validation_err:
                    # Log but don't block — AI output may be partially valid
                    logger.warning(f"[AI] Response validation warning: {validation_err}")
                    if "proposed_mutation" in parsed_json:
                        parsed_json["proposed_delta"] = parsed_json["proposed_mutation"]
                    if "diagnosis" in parsed_json:
                        parsed_json["rationale"] = parsed_json["diagnosis"]

                # 5. Token Accounting Log
                log = SetupLLMInferenceLog(
                    model_name=model_name,
                    prompt_version=prompt_version,
                    system_prompt_hash=system_hash,
                    user_prompt_hash=user_hash,
                    payload_hash=payload_hash,
                    token_input=tokens_in,
                    token_output=tokens_out,
                    estimated_cost=(tokens_in * 0.00000015) + (tokens_out * 0.0000006),
                    latency_ms=latency,
                    status="COMPLETED",
                    retry_count=attempt
                )
                session.add(log)
                session.flush()
                
                return parsed_json, log.llm_request_id

            except Exception as e:
                if attempt == max_retries - 1:
                    log = SetupLLMInferenceLog(
                        model_name=model_name,
                        prompt_version=prompt_version,
                        system_prompt_hash=system_hash,
                        user_prompt_hash=user_hash,
                        status="FAILED",
                        failure_reason=str(e),
                        retry_count=attempt
                    )
                    session.add(log)
                    session.flush()
                    raise RuntimeError(f"[LLM FAILURE] {e}")

class IGTREvidenceCustodianAgent:
    """Garante que toda ação crítica gere evidência persistida."""
    @staticmethod
    def persist_evidence(session: Session, version_id: str, markdown_content: str) -> str:
        evidence = SetupEvidenceRegistry(
            version_id=version_id,
            markdown_content=markdown_content,
            status="CREATED"
        )
        session.add(evidence)
        session.flush()
        
        Wave1EventBus.publish(session, "setup.evidence.persisted", "N/A", {"evidence_id": evidence.evidence_id})
        return evidence.evidence_id
