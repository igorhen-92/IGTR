import os
import time
import random
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.wave2_research import ResearchIntelligenceEngine
from src.core.wave1_agents import IGTRQuantIntegrityAgent
from src.models.wave2 import AIMetaMemory, DeadZoneRegistry
from src.models.wave1 import SetupInstance

def run_w2_p4_research_pilot():
    print("--- IGTR WAVE 2 P4: RESEARCH PRIORITIZATION & ALPHA DISCOVERY ---")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        
        real_instance = session.query(SetupInstance).first()
        dummy_instance_id = real_instance.instance_id if real_instance else "w2-p4-dummy-instance"

        print("[1] Registrando Dead Zone (Ex: RSI > 80 em Bear Market)...")
        # Cria uma Dead Zone ativa
        dead_zone = {
            "zone_signature": "RSI_OVERBOUGHT_BEAR",
            "toxic_parameters": {"rsi_period": 14, "rsi_overbought": 80},
            "primary_failure_reason": "COLLAPSED_IN_OOS"
        }
        
        # Simulação: IA tenta 3 parâmetros.
        # Proposta 1: Bate na Dead Zone
        # Proposta 2: Passa limpa, mas custa caro
        # Proposta 3: Passa limpa e custa barato (High Scientific Score)
        
        proposals = [
            {
                "id": "Proposal A (Toxic Region)",
                "params": {"rsi_period": 14, "rsi_overbought": 80, "stop_loss": 0.05},
                "metrics": {"winrate": 0.50, "max_drawdown": 0.15, "in_sample_sharpe": 2.0, "out_of_sample_sharpe": 1.5, "degradation_ratio": 0.75, "effective_diversification": 5.0, "computational_cost": 10.0, "temporal_score": 1.5}
            },
            {
                "id": "Proposal B (Expensive Alpha)",
                "params": {"rsi_period": 21, "rsi_overbought": 70, "stop_loss": 0.05},
                "metrics": {"winrate": 0.55, "max_drawdown": 0.10, "in_sample_sharpe": 2.5, "out_of_sample_sharpe": 2.0, "degradation_ratio": 0.8, "effective_diversification": 5.0, "computational_cost": 500.0, "temporal_score": 2.0}
            },
            {
                "id": "Proposal C (Efficient Alpha)",
                "params": {"mac_fast": 12, "mac_slow": 26, "stop_loss": 0.02},
                "metrics": {"winrate": 0.55, "max_drawdown": 0.10, "in_sample_sharpe": 2.5, "out_of_sample_sharpe": 2.0, "degradation_ratio": 0.8, "effective_diversification": 5.0, "computational_cost": 5.0, "temporal_score": 2.0}
            }
        ]
        
        for p in proposals:
            print(f"\nEvaluating {p['id']}:")
            print(f"Parameters: {p['params']}")
            
            # Checa Dead Zone ANTES de mandar pro modelo (simulado aqui na mesma pipeline)
            dz_check = ResearchIntelligenceEngine.evaluate_dead_zone_risk(p["params"], [dead_zone])
            
            # Junta métricas
            metrics = {**p["metrics"], **dz_check}
            if dz_check["is_dead_zone"]:
                metrics["dead_zone_reason"] = dz_check["reason"]
            
            status = IGTRQuantIntegrityAgent.evaluate_for_promotion(
                metrics, session=session, instance_id=dummy_instance_id, proposed_delta=p["params"]
            )
            print(f"Governance Status: {status}")
            if status == "CANDIDATE_FOR_REVIEW":
                print(f"-> Scientific Score: {metrics.get('scientific_score')}")
            
            if status == "TOXIC_REGION":
                print(f"[!] Blocked by Dead Zone. Saved computational resources.")

        session.commit()
        
        print("\n[2] Verificando AI Meta-Memory Logs no Database:")
        memories = session.query(AIMetaMemory).filter_by(instance_id=dummy_instance_id).all()
        for mem in memories:
            if "Dead Zone" in mem.failure_reason:
                print(f"-> Memory Type: {mem.memory_type} | Reason: {mem.failure_reason}")
            
        # Cleanup
        session.query(AIMetaMemory).filter(AIMetaMemory.failure_reason.like("%Dead Zone%")).delete(synchronize_session=False)
        session.commit()

if __name__ == "__main__":
    run_w2_p4_research_pilot()
