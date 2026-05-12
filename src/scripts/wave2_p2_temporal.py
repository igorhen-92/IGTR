import os
import time
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.wave2_temporal import WalkForwardEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent
from src.models.wave2 import SetupValidationMetrics, AIMetaMemory
from src.models.wave1 import SetupExperiment, SetupInstance

def run_w2_p2_temporal_pilot():
    print("--- IGTR WAVE 2 P2: TEMPORAL INTELLIGENCE & OOS VALIDATION ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        
        # Simula instâncias e experimentos (Mutações testadas)
        print("[1] Executando simulações de Walk Forward Analysis...")
        
        # Exemplo 1: Setup que foi incrível no passado mas sangra hoje (COLLAPSED)
        in_sample_1 = [0.01, 0.02, 0.015, -0.005, 0.03, 0.01] # Bons retornos em 2021
        oos_1 = [-0.02, -0.03, -0.01, -0.05, -0.01, -0.02] # Sanguinolento hoje
        
        # Exemplo 2: Setup que sobrevive bravamente ao longo do tempo (STABLE)
        in_sample_2 = [0.01, 0.005, 0.01, -0.005, 0.01]
        oos_2 = [0.008, 0.006, 0.012, -0.008, 0.009]
        
        simulations = [
            {"id": "Setup A (Lucky Slice)", "is": in_sample_1, "oos": oos_1, "wr": 0.40},
            {"id": "Setup B (True Alpha)", "is": in_sample_2, "oos": oos_2, "wr": 0.55}
        ]
        
        for sim in simulations:
            metrics = WalkForwardEngine.evaluate_temporal_robustness(sim["is"], sim["oos"])
            metrics["winrate"] = sim["wr"]
            metrics["max_drawdown"] = 0.15
            
            print(f"\nEvaluating {sim['id']}:")
            print(f"IS Sharpe: {metrics['in_sample_sharpe']} | OOS Sharpe: {metrics['out_of_sample_sharpe']}")
            print(f"Decay Classification: {metrics['decay_classification']}")
            
            # Submete a Governança
            # Pega uma instance_id real para evitar FK violation
            from src.models.wave1 import SetupInstance
            real_instance = session.query(SetupInstance).first()
            dummy_instance_id = real_instance.instance_id if real_instance else "w2-p2-dummy-instance"

            status = IGTRQuantIntegrityAgent.evaluate_for_promotion(
                metrics, session=session, instance_id=dummy_instance_id, proposed_delta={"dummy_param": 10}
            )
            print(f"Governance Status: {status}")
            
            if status == "REJECTED":
                print(f"[!] Setup rejected by OOS Decay. Logging to AI Meta-Memory.")
        
        session.commit()
        
        print("\n[2] Verificando AI Meta-Memory Logs no Database:")
        memories = session.query(AIMetaMemory).filter_by(instance_id=dummy_instance_id).all()
        for mem in memories:
            print(f"-> Memory Type: {mem.memory_type} | Reason: {mem.failure_reason}")
            
        # Cleanup
        session.query(AIMetaMemory).filter_by(instance_id=dummy_instance_id).delete()
        session.commit()

if __name__ == "__main__":
    run_w2_p2_temporal_pilot()
