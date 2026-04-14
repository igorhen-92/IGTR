import json
import os

TRACE_PATH = "src/dashboard/data/validation_trace.json"
DECISIONS_PATH = "src/dashboard/data/directorate_decisions.json"

def generate_report():
    with open(TRACE_PATH, "r") as f: traces = json.load(f)
    try:
        with open(DECISIONS_PATH, "r") as f: decisions = json.load(f)
    except:
        decisions = []
    
    total_cycles = len(traces)
    total_candidates = sum(t["epoch_metadata"]["total_candidates_generated"] for t in traces)
    total_early_kills = sum(t["epoch_metadata"].get("early_kills", 0) for t in traces)
    total_bypassed = sum(t["epoch_metadata"].get("bypassed", 0) for t in traces)
    total_approved = sum(t["epoch_metadata"].get("approved", 0) for t in traces)
    total_time = sum(t["epoch_metadata"].get("execution_time_sec", 0) for t in traces)
    total_vetoes = sum(t["epoch_metadata"].get("directorate_vetos", 0) for t in traces)
    
    avg_success_rate = (total_approved / max(1, total_candidates)) * 100
    
    # Coverage
    coverage = {}
    for t in traces:
        target = t["epoch_metadata"]["orchestrator_target"]
        coverage[target] = coverage.get(target, 0) + 1
        
    report = []
    report.append(f"=====================================")
    report.append(f"📊 RELATÓRIO DA MARATONA DE SOBERANIA")
    report.append(f"=====================================")
    report.append(f"Total de Ciclos: {total_cycles}")
    report.append(f"Tempo Total: {round(total_time, 2)}s (Media: {round(total_time/max(1, total_cycles), 2)}s/ciclo)")
    report.append(f"Candidatos Gerados (Block 7): {total_candidates}")
    report.append(f"Early Kills (CPU Salva): {total_early_kills}")
    report.append(f"Repetições Evitadas (Memory Bypass): {total_bypassed}")
    report.append(f"Aprovados pelo Quant (P0.5): {total_approved}")
    report.append(f"VETADOS pelo Directorate (Block 4): {total_vetoes}")
    report.append(f"Taxa Absoluta de Aprovação Global: {round(avg_success_rate, 2)}%")
    report.append(f"\n🗺️ COBERTURA DE ORQUESTRAÇÃO ABSOLUTA (Block 5):")
    for k, v in sorted(coverage.items()):
        report.append(f" - {k}: {v} ciclos exploratórios distribuídos e auto-equilibrados.")
    report.append(f"=====================================")
    
    with open("marathon_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report))

if __name__ == "__main__":
    generate_report()
