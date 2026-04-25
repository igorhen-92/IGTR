import logging
from typing import Dict, Any, List

class ConsensusEngine:
    """
    Protocolo de Consenso da Agent Factory Lote 25 (Zero-Touch V7).
    A promoção OOS Exige Votação Unânime e Explícita (3/3 APTO).
    Qualquer Veto Aborta o processo físico de Go-Live.
    """
    def __init__(self):
        self.logger = logging.getLogger("ConsensusEngine")
        self.required_agents = ["ReviewerAgent", "QAAgent", "RobustnessAgent"]

    def evaluate_variant(self, setup_metadata: Dict[str, Any], agent_votes: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Avalia o consenso do painel sobre uma Variante Mock/Setup.
        :param setup_metadata: Dados gerais da Variante.
        :param agent_votes: Dicionario de Votos { 'ReviewerAgent': {'vote': 'APROVADO', 'reason': '...'} }
        """
        vetos: List[str] = []
        aprovados = 0

        # Verifica se todos os agentes obrigatórios compareceram.
        for req_agent in self.required_agents:
            if req_agent not in agent_votes:
                msg = f"FALTA_QUORUM: O agente estatutário {req_agent} falhou ou desabou antes do voto. Promoção Abortada."
                self.logger.error(msg)
                vetos.append(msg)
                continue
                
            agent_verdict = agent_votes[req_agent]
            decision = str(agent_verdict.get("vote", "REPROVADO")).upper()
            reason = agent_verdict.get("reason", "Sem parecer formal detectado.")
            
            if decision != "APROVADO":
                msg = f"VETO ({req_agent}): {reason}"
                self.logger.warning(msg)
                vetos.append(msg)
            else:
                aprovados += 1

        is_promoted = (len(vetos) == 0 and aprovados == len(self.required_agents))
        
        return {
            "setup_id": setup_metadata.get("id", "UNKNOWN"),
            "status": "PROMOTED" if is_promoted else "VETOED",
            "aprovacoes": aprovados,
            "quorum_total": len(self.required_agents),
            "vetos": vetos
        }
