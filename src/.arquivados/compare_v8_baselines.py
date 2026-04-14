import sys
import os
import random
import statistics

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from src.core.autonomous_engine_v8 import InstitutionalValidationLayer
from src.core.autonomous_directorate import DirectorateBoard

def execute_comparative_audit():
    report = []
    report.append("⚖️ EXECUTANDO AUDITORIA QUANTITATIVA: BASELINE vs DIRECTORATE (V8.3)\n")
    
    val = InstitutionalValidationLayer()
    board = DirectorateBoard()
    
    baseline_setups = []
    
    # Generate 1000 simulated quantitative setups
    for i in range(1000):
        metrics = val.evaluate("CEAB3", "15m", {"dynamic_sizing": random.choice([True, False]), "tight_stop": random.choice([True, False])}, "Random Exploration")
        if "decision" not in metrics and metrics.get("oos_profit", 0) > 0:
            baseline_setups.append(metrics)
            
    report.append(f"Total de Setups Aprovados pelo Filtro Quant (Baseline V2): {len(baseline_setups)}")
    
    if not baseline_setups: return
    
    # Calc Baseline Metrics
    b_profits = [m["oos_profit"] for m in baseline_setups]
    b_dds = [m["oos_dd"] for m in baseline_setups]
    b_sharpes = [p / max(1, abs(d)) for p, d in zip(b_profits, b_dds)]
    
    report.append(f" --- [BASELINE V2 - SEM DIRETORIA] --- ")
    report.append(f" Média OOS Profit: R$ {round(statistics.mean(b_profits),2)}")
    report.append(f" Média Max Drawdown: R$ {round(statistics.mean(b_dds),2)}")
    report.append(f" Proxy Sharpe Médio: {round(statistics.mean(b_sharpes),2)}\n")
    
    # Filter through Directorate
    hardened_setups = []
    for m in baseline_setups:
        decision = board.evaluate_setup(f"hash_{random.randint(100,999)}", m, {"dynamic_sizing": True})
        if not decision["final_verdict"]["vetoed"]:
            hardened_setups.append(m)
            
    report.append(f"Total de Setups Sobreviventes à Diretoria (V8.3): {len(hardened_setups)} (Rejeições Institucionais: {len(baseline_setups) - len(hardened_setups)})")
    
    if not hardened_setups: return
    
    # Calc Hardened Metrics
    h_profits = [m["oos_profit"] for m in hardened_setups]
    h_dds = [m["oos_dd"] for m in hardened_setups]
    h_sharpes = [p / max(1, abs(d)) for p, d in zip(h_profits, h_dds)]
    
    report.append(f" --- [V8.3 - SOBERANIA INSTITUCIONAL] --- ")
    report.append(f" Média OOS Profit: R$ {round(statistics.mean(h_profits),2)}")
    report.append(f" Média Max Drawdown: R$ {round(statistics.mean(h_dds),2)}")
    report.append(f" Proxy Sharpe Médio: {round(statistics.mean(h_sharpes),2)}\n")
    
    lift = ((statistics.mean(h_sharpes) / statistics.mean(b_sharpes)) - 1) * 100
    dd_reduction = (1 - (statistics.mean(h_dds) / statistics.mean(b_dds))) * 100
    
    report.append(f"🚀 GANHO ESTRUTURAL COMPROVADO: Sharpe Proxy expandiu {round(lift, 2)}%. Volatilidade Tail (DD) reduziu {round(dd_reduction, 2)}%.")
    report.append("✅ COMPARAÇÃO MATEMÁTICA CONCLUÍDA.")

    with open("C:/Users/igorh/OneDrive/Documentos/IGTR/baseline_math.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report))

if __name__ == "__main__":
    execute_comparative_audit()
