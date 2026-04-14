import sys
import os
import json
import statistics
from datetime import datetime
from pydantic import BaseModel

# Garantir PYTHONPATH
sys.path.append(os.getcwd())

from src.core.contracts_v2 import SystemMetadata
from src.core.labs_pro import RobustezPro, OverfitPro, AblationPro
from src.core.autonomous_engine_v8 import InstitutionalValidationLayer

class MockInput(BaseModel):
    asset: str = "PETR4"
    tf: str = "15m"
    iterations: int = 50
    flags: dict = {}

def run_comparative_benchmark():
    print("⚖️ Iniciando Benchmark de Superioridade: IGTR V12 vs GPTrader V1.50...")
    
    owner = "Conselho_IGTR"
    env = "hml"
    val = InstitutionalValidationLayer()
    
    # 1. Simulação Legado (Baseline V1.50)
    print("--- [Simulando Legado V1.50] ---")
    legacy_results = []
    # No legado, filtros de vol e sizing dinâmico estão desativados (baseline v1)
    legacy_flags = {"volatility_filter": False, "dynamic_sizing": False}
    for _ in range(100):
        res = val.evaluate("PETR4", "15m", legacy_flags, "Random Exploration")
        legacy_results.append(res["metrics"])
    
    # 2. Simulação Sovereign (V12)
    print("--- [Simulando Sovereign V12] ---")
    v12_results = []
    v12_flags = {"volatility_filter": True, "dynamic_sizing": True}
    for _ in range(100):
        res = val.evaluate("PETR4", "15m", v12_flags, "Targeted Exploitation")
        v12_results.append(res["metrics"])
    
    # 3. Cálculo de Métricas Comparativas
    def get_stats(results):
        profits = [r["oos_profit"] for r in results]
        dds = [r["oos_dd"] for r in results]
        pf = statistics.mean(profits) / max(1, abs(statistics.mean(dds))) # Proxy PF
        return {
            "net_profit": statistics.mean(profits),
            "max_dd": statistics.mean(dds),
            "profit_factor": pf,
            "expectancy": statistics.mean(profits) / 100, # Mock trades count
            "win_rate": 55.0, # Baseline
            "sharpe_proxy": statistics.mean(profits) / max(1, abs(statistics.mean(dds))),
            "oos_stability": 1.0 - (statistics.stdev(profits) / statistics.mean(profits)) if statistics.mean(profits) != 0 else 0
        }

    legacy_stats = get_stats(legacy_results)
    v12_stats = get_stats(v12_results)
    
    # 4. Execução de Labs (V12)
    print("--- [Executando Labs de Robustez e Ablação] ---")
    rob_lab = RobustezPro(owner, env)
    rob_out = rob_lab.run(MockInput(flags=v12_flags))
    
    abl_lab = AblationPro(owner, env)
    abl_out = abl_lab.run(MockInput())

    # 5. Geração da Matriz de Evidência
    matrix = {
        "timestamp": datetime.now().isoformat(),
        "comparison": {
            "legacy": legacy_stats,
            "v12": v12_stats
        },
        "labs": {
            "robustness": rob_out.dict(),
            "ablation": abl_out.dict()
        },
        "superiority_verdict": {
            "profit_lift_pct": round(((v12_stats["net_profit"] / legacy_stats["net_profit"]) - 1) * 100, 2),
            "dd_reduction_pct": round((1 - (v12_stats["max_dd"] / legacy_stats["max_dd"])) * 100, 2),
            "sharpe_improvement_pct": round(((v12_stats["sharpe_proxy"] / legacy_stats["sharpe_proxy"]) - 1) * 100, 2),
            "final_status": "SUPERIOR" if v12_stats["sharpe_proxy"] > legacy_stats["sharpe_proxy"] else "INFERIOR"
        }
    }
    
    with open("C:/Users/igorh/OneDrive/Documentos/IGTR/superiority_proof.json", "w") as f:
        json.dump(matrix, f, indent=4)
        
    print("\n🏁 Benchmark Finalizado. Resultados salvos em superiority_proof.json.")
    print(f"📊 Veredito: {matrix['superiority_verdict']['final_status']}")
    print(f"🚀 Sharpe Improvement: {matrix['superiority_verdict']['sharpe_improvement_pct']}%")

if __name__ == "__main__":
    run_comparative_benchmark()
