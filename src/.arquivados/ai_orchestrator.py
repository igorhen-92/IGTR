import os
import json
from datetime import datetime
from sqlalchemy.orm import Session
from src.models.ops import AgentTask, AIUsageLog, AlertResult, AdvisoryResult
from src.utils.logger import base_logger as logger

class AIOrchestrator:
    """
    Simulates the Control Plane and AI routing layer for IGTR Fase 8.
    Analyzes existing alerts and constructs a brief CEO report,
    simulating an LLM interaction and logging its usage.
    """
    
    def process_agent_task(self, session: Session, task_text: str, pipeline_run_id: int) -> AgentTask:
        """
        Receives a command (e.g., from Telegram/Mobile), executes it via 'AI',
        and tracks usage tokens.
        """
        logger.info(f"Processing Mobile/Agent task: '{task_text}'")
        
        # 1. Register Task
        agent_task = AgentTask(
            command_text=task_text,
            status="running"
        )
        session.add(agent_task)
        session.flush()

        # 2. Fetch Data representing "Context Injection" for the AI
        alerts = session.query(AlertResult).filter(AlertResult.pipeline_run_id == pipeline_run_id).all()
        advisories = session.query(AdvisoryResult).filter(AdvisoryResult.pipeline_run_id == pipeline_run_id).all()
        
        if not alerts:
            agent_task.result_text = "Nenhum dado encontrado para a rodada solicitada."
            agent_task.status = "failed"
            session.commit()
            return agent_task

        # 3. Simulate AI Summarization (Report-as-Configuration)
        positives = [a for a in alerts if a.classification == "positivo"]
        negatives = [a for a in alerts if a.classification == "negativo"]
        
        report_lines = [
            f"🎯 REPORT EXECUTIVO VIA MOBILE (Run {pipeline_run_id})",
            f"Ativos processados: {len(alerts)}",
            f"Oportunidades de Compra: {len(positives)}",
            f"Sinais de Queda: {len(negatives)}",
        ]
        
        # Simulated intelligent consensus
        inconsistencies = [adv for adv in advisories if not adv.is_consistent]
        if inconsistencies:
            report_lines.append(f"⚠️ Atenção do Conselho: Encontradas {len(inconsistencies)} inconsistências algorítmicas.")

        result_text = "\n".join(report_lines)
        
        # 4. Save Task Result
        agent_task.result_text = result_text
        agent_task.status = "executed"
        
        # 5. Save AI Usage Log
        usage_log = AIUsageLog(
            agent_task_id=agent_task.id,
            pipeline_run_id=pipeline_run_id,
            model_provider="stub-openai-gpt4o",
            tokens_used=150 + len(alerts) * 10,
            action_type="summarize_alert"
        )
        session.add(usage_log)
        session.commit()
        
        logger.info(f"Task {agent_task.id} completed. Tokens logged.")
        return agent_task
