from datetime import datetime
import json
from src.services.ai.ai_orchestrator import AIOrchestrator

class SystemMessageDispatcher:
    """
    Sistema de Despacho de Mensagens Multi-Agente (30-Agent Orchestration).
    Enforce roteamento de contexto baseado em papéis (Blueprint Unificado V2).
    """
    
    def __init__(self):
        self.orchestrator = AIOrchestrator()
        self.active_roles = {
            "RESEARCH_DIRECTOR": self._build_director_prompt,
            "QUANT_ARCHITECT": self._build_quant_prompt,
            "OVERFIT_RISK_MANAGER": self._build_risk_prompt,
            "COMPLIANCE_QA": self._build_qa_prompt
        }
        
    def dispatch_decision(self, role: str, asset: str, data_context: dict) -> dict:
        """
        Roteia o contexto isolado para a Persona Cognitiva desejada através do Orchestrator.
        """
        if role not in self.active_roles:
            raise ValueError(f"Papel '{role}' não catalogado na Fábrica de Agentes.")
            
        system_prompt = self.active_roles[role](data_context)
        
        # Meta payload para log em banco de dados: 
        # O AIOrchestrator vai registrar usando a 'phase' como definidor do agente.
        orchestrator_ctx = {
            "phase": f"AGENT_ROLE:{role}",
            "asset": asset,
            "job_id": data_context.get("job_id", f"DISPATCH_{datetime.now().strftime('%Y%m%d%H%M')}"),
            "setup_id": data_context.get("setup_id", "DYNAMIC_AGENT_CALL")
        }
        
        print(f"[{datetime.now()}] [DISPATCHER] Acionando Papel: {role} para {asset}...")
        
        try:
            return self.orchestrator.consult(system_prompt, orchestrator_ctx)
        except Exception as e:
            return {
                "hipotese": f"Fallback Error on {role}",
                "mutacao_proposta": "NONE",
                "justificativa": f"System errored on payload dispatch: {str(e)}",
                "risco_esperado": "ALTO",
                "criterio_de_descarte": "TIMEOUT",
                "decisao": "ABORTAR"
            }

    def _build_director_prompt(self, ctx: dict) -> str:
        return (
            "Você é o EvolutionDirector (C-Level). Sua responsabilidade é definir a Tese MACRO do ativo.\n"
            "Dado o contexto operacional, defina uma hipótese forte e sugira qual arquitetura técnica devemos alterar (e.g. Trend, Mean Reversion).\n\n"
            f"Contexto do Mercado Diário: {json.dumps(ctx, indent=2)}\n"
        )
        
    def _build_quant_prompt(self, ctx: dict) -> str:
        return (
            "Você é o QuantArchitect. Foque ESTRITAMENTE em micro-parâmetros (Períodos de Média, Multiplicadores de Volatilidade, ATR).\n"
            "Não opine sobre risco de falência, apenas gere a `mutacao_proposta` para a hipótese vigente.\n\n"
            f"Contexto de Métricas Atuais (Base): {json.dumps(ctx, indent=2)}\n"
        )
        
    def _build_risk_prompt(self, ctx: dict) -> str:
        return (
            "Você é o OverfitRiskManager. Analise a distribuição de Trades e o PBO (Probability of Backtest Overfitting).\n"
            "Se vir parâmetros muito 'otimizados' ou 'curvos' para um Regime isolado, aplique 'decisao': 'ABORTAR'.\n\n"
            f"Distribuição OOS e IS: {json.dumps(ctx, indent=2)}\n"
        )
        
    def _build_qa_prompt(self, ctx: dict) -> str:
        return (
            "Você é a QualityAssurance. Sua meta é encontrar o 'Furo da Bala'. Existe algum gap operacional como falta de liquidez, falha de D+1 ou bid-ask spread invisível que mata o setup?\n"
            "Reveja as falhas D+1 físicas reportadas.\n\n"
            f"Log D+1 e Execution Cost: {json.dumps(ctx, indent=2)}\n"
        )
