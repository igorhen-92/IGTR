import os
import time
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.wave2_portfolio import PortfolioIntelligenceEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent
from src.models.wave2 import AIMetaMemory
from src.models.wave1 import SetupInstance

def run_w2_p3_portfolio_pilot():
    print("--- IGTR WAVE 2 P3: PORTFOLIO INTELLIGENCE & CLUSTER RISK ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        
        real_instance = session.query(SetupInstance).first()
        dummy_instance_id = real_instance.instance_id if real_instance else "w2-p3-dummy-instance"

        print("[1] Populando Matriz de Retornos do Portfólio (10 Setups Ativos)...")
        # Simula 10 setups no portfólio. Vamos criar o "Setup 1" como um setup base.
        base_returns = [0.01, -0.02, 0.03, 0.01, -0.01, 0.04, 0.02, -0.01, 0.01, 0.05]
        
        portfolio_matrix = {}
        for i in range(1, 11):
            # Adiciona pequeno ruído para não ser 100% igual
            portfolio_matrix[f"Setup_{i}"] = [r + random.uniform(-0.005, 0.005) for r in base_returns]
            
        print(f"Portfólio atual contém {len(portfolio_matrix)} estratégias.")
        
        # O Candidato A é muito diferente (Alpha Independente)
        candidate_a_returns = [-0.01, 0.05, -0.01, -0.02, 0.03, -0.01, -0.02, 0.04, -0.01, -0.02]
        
        # O Candidato B é quase igual ao Setup_1 (Diversificação Fake / Crowding)
        candidate_b_returns = [r + random.uniform(-0.001, 0.001) for r in portfolio_matrix["Setup_1"]]

        simulations = [
            {"id": "Candidate A (Independent Alpha)", "returns": candidate_a_returns, "wr": 0.55, "is": [0.01]*5, "oos": [0.01]*5},
            {"id": "Candidate B (Fake Diversification)", "returns": candidate_b_returns, "wr": 0.55, "is": [0.01]*5, "oos": [0.01]*5}
        ]
        
        for sim in simulations:
            print(f"\nEvaluating {sim['id']}:")
            
            # Checa Synthetic Concentration
            overlap_metrics = PortfolioIntelligenceEngine.evaluate_synthetic_concentration(sim["returns"], portfolio_matrix)
            
            # Junta métricas (Simulando WFA passando liso)
            metrics = {
                "winrate": sim["wr"],
                "max_drawdown": 0.10,
                "sharpe": 1.5,
                "temporal_score": 1.2,
                "decay_classification": "STABLE",
                **overlap_metrics
            }
            
            print(f"Max Correlation with Portfolio: {metrics['max_correlation']}")
            
            status = IGTRQuantIntegrityAgent.evaluate_for_promotion(
                metrics, session=session, instance_id=dummy_instance_id, proposed_delta={"dummy_param": 99}
            )
            print(f"Governance Status: {status}")
            
            if status == "SYSTEMIC_RISK":
                print(f"[!] Setup rejected by Synthetic Concentration. Logging to AI Meta-Memory.")

        session.commit()
        
        print("\n[2] Verificando AI Meta-Memory Logs no Database:")
        memories = session.query(AIMetaMemory).filter_by(instance_id=dummy_instance_id).all()
        for mem in memories:
            if "Synthetic Concentration" in mem.failure_reason:
                print(f"-> Memory Type: {mem.memory_type} | Reason: {mem.failure_reason}")
            
        # Cleanup
        session.query(AIMetaMemory).filter(AIMetaMemory.failure_reason.like("%Synthetic Concentration%")).delete(synchronize_session=False)
        session.commit()

if __name__ == "__main__":
    run_w2_p3_portfolio_pilot()
