from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

# ==========================================
# 15 MANDATORY INSTITUTIONAL CONTRACTS
# ==========================================

class ContractBase(BaseModel):
    owner: str = "IGTR_MOTOR"
    trigger: str = "Automated"
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    blocking_rules: List[str]
    persistence: str = "igtr_sovereign.db"
    evidence_required: bool = True
    tests_required: bool = True
    approval_gate: str = "Automatic or Manual"
    rollback_policy: str = "Log Incident and Terminate"

class ContractUniversalPipelineV1(ContractBase):
    pass

class ContractLibraryComplianceV1(ContractBase):
    pass

class ContractShadowExecutionV1(ContractBase):
    pass

class ContractTelegramDeliveryV1(ContractBase):
    pass

class ContractLibraryFailureBlockV1(ContractBase):
    pass

class ContractEvolutionJobV1(ContractBase):
    pass

class ContractGeminiPlanningV1(ContractBase):
    pass

class ContractGeminiRefinementV1(ContractBase):
    pass

class ContractLlmRoutingPolicyV1(ContractBase):
    pass

class ContractLlmFallbackPolicyV1(ContractBase):
    pass

class ContractSetupSelectionFrontV1(ContractBase):
    pass

class ContractSetupDocumentationV1(ContractBase):
    pass

class ContractShortlistAndElectionV1(ContractBase):
    pass

class ContractPromotionLabProdV1(ContractBase):
    pass

class ContractEvidencePackV1(ContractBase):
    pass

def load_contracts():
    return {
        "UNIVERSAL_PIPELINE": ContractUniversalPipelineV1(inputs={}, outputs={}, blocking_rules=["Must traverse all 11 libraries"]),
        "LIBRARY_COMPLIANCE": ContractLibraryComplianceV1(inputs={}, outputs={}, blocking_rules=["Missing attribute raises incident"]),
        "SHADOW_EXECUTION": ContractShadowExecutionV1(inputs={"mode":"SHADOW"}, outputs={}, blocking_rules=["Must send Telegram with [SHADOW] marker"]),
        "TELEGRAM_DELIVERY": ContractTelegramDeliveryV1(inputs={}, outputs={}, blocking_rules=["API error is incident, not silent failure"]),
        "LIBRARY_FAILURE_BLOCK": ContractLibraryFailureBlockV1(inputs={}, outputs={}, blocking_rules=["Trade gets blocked immediately"]),
        "EVOLUTION_JOB": ContractEvolutionJobV1(inputs={}, outputs={}, blocking_rules=["Must process 68 assets x 10 vars x 4 phases"]),
        "GEMINI_PLANNING": ContractGeminiPlanningV1(inputs={}, outputs={}, blocking_rules=["Must use gemini-1.5-pro or flash"]),
        "GEMINI_REFINEMENT": ContractGeminiRefinementV1(inputs={}, outputs={}, blocking_rules=["Must use real historical market data context"]),
        "LLM_ROUTING": ContractLlmRoutingPolicyV1(inputs={}, outputs={}, blocking_rules=["Route intelligently based on token count context"]),
        "LLM_FALLBACK": ContractLlmFallbackPolicyV1(inputs={}, outputs={}, blocking_rules=["Fallback to GPT-4 mini if GOOGLE_API_KEY rate limited/offline"]),
        "SETUP_FRONT": ContractSetupSelectionFrontV1(inputs={}, outputs={}, blocking_rules=["Render dashboard must be single source of truth for selections"]),
        "SETUP_DOC": ContractSetupDocumentationV1(inputs={}, outputs={}, blocking_rules=["Required fields: net_profit, expectancy, winrate"]),
        "SHORTLIST_ELECTION": ContractShortlistAndElectionV1(inputs={}, outputs={}, blocking_rules=["Elected variants must have Sharpe > 1.0"]),
        "PROMOTION": ContractPromotionLabProdV1(inputs={}, outputs={}, blocking_rules=["Requires human verification check via dashboard"]),
        "EVIDENCE_PACK": ContractEvidencePackV1(inputs={}, outputs={}, blocking_rules=["Log everything to physical files AND database"])
    }
