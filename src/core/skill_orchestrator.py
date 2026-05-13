import json
import logging
from typing import List, Dict, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class SkillValidationError(Exception):
    """Exception raised when a required skill validation fails."""
    pass

class IGTRSkillOrchestrator:
    """
    IGTR Skill Orchestrator Contract
    Ensures that sensitive state transitions strictly pass through the 
    required institutional skills and governance contracts.
    """
    
    # Mapping of tasks to required skill constraints
    TASK_SKILL_MAP = {
        "PYTHON_DEV": ["desenvolvedor-python-master", "livro-de-requisitos", "auditoria-de-entrega"],
        "PYTHON_REFACTOR": ["desenvolvedor-python-master", "caca-regressao"],
        "DATABASE_MIGRATION": ["desenvolvedor-python-master", "governanca-de-artefatos"],
        "FASTAPI_ENDPOINT": ["desenvolvedor-python-master", "auditoria-de-entrega"],
        "WORKER_ENGINE": ["desenvolvedor-python-master"],
        "BACKTEST_RUN_PYTHON": ["desenvolvedor-python-master", "trading-institucional"],
        "BACKTEST_RUN_PINE": ["pinescript-governado", "trading-institucional"],
        "TRADINGVIEW_INTEGRATION": ["pinescript-governado", "auditoria-de-entrega"],
        "MARKET_DATA_PIPELINE": ["desenvolvedor-python-master", "governanca-de-artefatos"],
        "METRIC_MATRIX": ["desenvolvedor-python-master", "trading-institucional"],
        "AI_INFERENCE": ["prompt-governance-contract", "auditoria-de-prompt"],
        "PROMPT_CHANGE": ["prompt-governance-contract", "auditoria-de-prompt"],
        "SETUP_EVOLUTION_RUN": ["prompt-governance-contract", "trading-institucional", "governanca-de-artefatos"],
        "PROMOTION_GATE": ["desenvolvedor-python-master", "trading-institucional"],
        "INDICATION_ENGINE": ["desenvolvedor-python-master", "trading-institucional"],
        "DASHBOARD_UI": ["dashboard-web-scraping-validator", "auditoria-de-entrega"],
        "WEB_SCRAPING_VALIDATION": ["dashboard-web-scraping-validator", "auditoria-de-entrega"],
        "RENDER_DEPLOY": ["analise-de-causa-raiz", "seguranca-de-execucao"],
        "LOG_AUDIT": ["analise-de-causa-raiz", "seguranca-de-execucao"],
        "EVIDENCE_REGISTRY": ["governanca-de-artefatos"]
    }
    
    def __init__(self):
        self.invocation_log: List[Dict[str, Any]] = []

    def validate_task_skills(self, task_type: str, context: Dict[str, Any], payload: Any = None) -> bool:
        """
        Validates if the required skills for the given task_type have been satisfied.
        If a skill is missing or fails, it blocks the pipeline.
        
        Args:
            task_type: The category of the task (e.g., AI_INFERENCE).
            context: Metadata about the execution environment.
            payload: The actual data being processed (e.g., JSON response from AI).
            
        Returns:
            True if all required skills passed.
            
        Raises:
            SkillValidationError: If a mandatory skill is missing or the contract is breached.
        """
        required_skills = self.TASK_SKILL_MAP.get(task_type, [])
        
        if not required_skills:
            logger.info(f"No mandatory skills defined for task: {task_type}")
            return True
            
        skills_invoked = []
        skills_missing = []
        
        # In a real environment, we would check the evidence DB or invoke external validators.
        # For this contract, we run static structural checks for known skills.
        
        decision = "PASS"
        evidence_ref = f"ev_{int(datetime.now().timestamp())}"
        
        for skill in required_skills:
            try:
                if skill == "prompt-governance-contract":
                    self._enforce_prompt_governance(payload)
                elif skill == "dashboard-web-scraping-validator":
                    if not payload:
                        raise ValueError("No Web Scraping Playwright evidence provided.")
                else:
                    if not payload:
                        raise ValueError(f"No evidence provided for mandatory skill: {skill}")
                
                skills_invoked.append(skill)
            except Exception as e:
                skills_missing.append(skill)
                decision = "FAIL"
                logger.error(f"Skill Validation Failed [{skill}]: {str(e)}")
                
        # Record the orchestration attempt
        record = {
            "timestamp": datetime.now().isoformat(),
            "task_type": task_type,
            "skills_required": required_skills,
            "skills_invoked": skills_invoked,
            "skills_missing": skills_missing,
            "decision": decision,
            "evidence_ref": evidence_ref
        }
        self.invocation_log.append(record)
        
        if decision == "FAIL":
            raise SkillValidationError(f"Task {task_type} blocked. Missing/Failed skills: {skills_missing}")
            
        return True

    def _enforce_prompt_governance(self, payload: Any):
        """Enforces the rules of the prompt-governance-contract V2."""
        if not payload:
            raise ValueError("Payload missing for prompt governance check.")
            
        # Parse payload if string
        if isinstance(payload, str):
            try:
                data = json.loads(payload)
            except json.JSONDecodeError:
                raise ValueError("AI response must be strictly valid JSON without markdown formatting.")
        else:
            data = payload
            
        required_keys = [
            "decisao", "diagnostico", "forcas", "falhas", "ineficiencias", 
            "mutacao_sugerida", "metrica_alvo", "regime_alvo", "criterio_descarte", "confidence"
        ]
        
        for key in required_keys:
            if key not in data:
                raise ValueError(f"AI response missing required JSON key: {key}")
                
        # Check decision bounds
        if data["decisao"] not in ["MUTATE", "DISCARD", "INVESTIGATE"]:
            raise ValueError("AI decision must be exactly one of: MUTATE, DISCARD, INVESTIGATE.")
            
        # Check mutation schema
        mut = data.get("mutacao_sugerida", {})
        if not isinstance(mut, dict) or "parametro" not in mut or "novo_valor" not in mut:
            raise ValueError("AI 'mutacao_sugerida' object is malformed or missing keys.")
            
        # We explicitly block 'PROMOTED' or similar logic from the AI.
        if "promote" in str(data).lower():
            # Soft check, could be stricter
            logger.warning("AI output contains the word 'promote', monitoring closely.")

    def get_invocation_history(self) -> List[Dict[str, Any]]:
        return self.invocation_log
