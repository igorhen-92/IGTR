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
    def evaluate_for_promotion(metrics: dict, session=None, instance_id=None, proposed_delta=None) -> str:
        """
        [P9 STATISTICAL REALITY FILTERS] & [WAVE 2 META-LEARNING]
        Leaderboard Governance: Define se a variante pode subir no Leaderboard.
        Robustness First: Penaliza estratégias com Sharpe gigante mas DD alto ou baixo Winrate.
        Registra falhas na AIMetaMemory.
        """
        wr = metrics.get("winrate", 0)
        sharpe = metrics.get("sharpe", 0)
        dd = metrics.get("max_drawdown", 1.0) # Assume 1.0 (100%) if not provided
        
        status = "CANDIDATE_FOR_REVIEW"
        reason = ""

        if dd > 0.4:
            status = "ROBUSTNESS_REJECTED" # Drawdown inaceitável
            reason = f"Unacceptable Drawdown {dd}"
        else:
            # [WAVE 2 P2] Temporal Validation (OOS)
            decay = metrics.get("decay_classification", "UNKNOWN")
            temporal_score = metrics.get("temporal_score", 0.0)
            
            if decay in ["COLLAPSED", "FRAGILE"]:
                status = "REJECTED"
                reason = f"OOS Failed. Decay: {decay}, Temporal Score: {temporal_score}"
            elif sharpe > 3.0 and decay == "UNKNOWN":
                status = "OVERFIT_RISK"
                reason = f"Sharpe {sharpe} suspiciously high, without OOS proof"
            elif wr < 0.45 or temporal_score < 0.5:
                status = "REJECTED"
                reason = f"Poor metrics: WR {wr}, Temporal Score {temporal_score}"
            
            # [WAVE 2 P3] Portfolio Governance (Synthetic Concentration)
            is_redundant = metrics.get("is_redundant", False)
            if is_redundant and status not in ["REJECTED", "ROBUSTNESS_REJECTED", "OVERFIT_RISK"]:
                status = "SYSTEMIC_RISK"
                reason = f"Synthetic Concentration: Overlap > 0.70 with setup {metrics.get('correlated_with')}"

            # [WAVE 2 P4] Dead Zone Block (Early Exit)
            is_dead_zone = metrics.get("is_dead_zone", False)
            if is_dead_zone:
                status = "TOXIC_REGION"
                reason = f"Blocked by Dead Zone: {metrics.get('matched_signature')} ({metrics.get('dead_zone_reason')})"
                
            # [WAVE 2 P4] Scientific Leaderboard Score
            if status == "CANDIDATE_FOR_REVIEW":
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

        # [WAVE 2 META-LEARNING]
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
            except Exception as e:
                pass # Fail softly on meta-learning

        return status

class IGTRAIAgent:
    """Consome a API da OpenAI (Live LLM) com rígida Token/Prompt Governance."""
    
    @staticmethod
    def generate_mutation_hypothesis(session, instance_id: str, current_metrics: dict) -> dict:
        import os
        import json
        import hashlib
        import openai
        from src.models.wave1 import SetupParameterBound, SetupLLMInferenceLog
        import time

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("[LLM FATAL] OPENAI_API_KEY ausente.")

        client = openai.OpenAI(api_key=api_key)
        model_name = 'gpt-4o-mini'

        # 1. Recuperar Bounds para compor o Prompt Determinístico
        bounds = session.query(SetupParameterBound).filter_by(instance_id=instance_id, is_active=True).all()
        bounds_info = {
            b.parameter_name: {"min": b.min_value, "max": b.max_value, "step": b.step_size}
            for b in bounds
        }

        # 2. Prompt Versioning & Hash
        prompt_version = "v1.0.P7"
        system_prompt = (
            "You are an expert Quantitative Trading AI (IGTR Pipeline). "
            "Your task is to analyze current strategy metrics and propose NEW parameter values. "
            "You MUST propose values strictly within the given BOUNDS and STEP sizes. "
            "You MUST output raw JSON without markdown formatting. "
            'Expected JSON schema: {"rationale": "Why you chose these values", "proposed_delta": {"fast_sma": float, "slow_sma": float}}'
        )
        user_prompt = f"Current Metrics: {json.dumps(current_metrics)}\nAllowed Bounds: {json.dumps(bounds_info)}"
        
        system_hash = hashlib.sha256(system_prompt.encode()).hexdigest()
        user_hash = hashlib.sha256(user_prompt.encode()).hexdigest()

        # 3. Executar Inferência Viva
        start_time = time.time()
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                # Use a dummy JSON if the key is dummy
                if "dummy" in api_key:
                    # SIMULATION MODE for Dummy Key
                    import random
                    latency = 500
                    tokens_in = 150
                    tokens_out = 40
                    proposed_fast = float(random.randint(5, 25))
                    proposed_slow = float(random.randint(30, 100))
                    raw_text = json.dumps({"rationale": "Simulated output due to dummy key", "proposed_delta": {"fast_sma": proposed_fast, "slow_sma": proposed_slow}})
                else:
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=0.4,
                        max_tokens=200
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
                    
                # 4. Token Accounting Log
                log = SetupLLMInferenceLog(
                    model_name=model_name,
                    prompt_version=prompt_version,
                    system_prompt_hash=system_hash,
                    user_prompt_hash=user_hash,
                    payload_hash=payload_hash,
                    token_input=tokens_in,
                    token_output=tokens_out,
                    estimated_cost=(tokens_in * 0.00000015) + (tokens_out * 0.0000006), # Approx 4o-mini cost
                    latency_ms=latency,
                    status="COMPLETED",
                    retry_count=attempt
                )
                session.add(log)
                session.flush()
                
                return parsed_json, log.llm_request_id

            except Exception as e:
                if attempt == max_retries - 1:
                    # Final Fail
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
