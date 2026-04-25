import csv
import json
import os
from datetime import datetime

class SystemicDiagnosticAgent:
    """
    Agente que diagnostica falha sistêmica quando 0 setups são promovidos.
    """
    def __init__(self):
        self.evidence_csv = os.path.join("C:\\Projetos\\IGTR", "evidence", "evolution_decisions.csv")
        self.report_path = os.path.join("C:\\Projetos\\IGTR", "evidence", "diagnostic_failure_report.json")

    def run_diagnostic(self):
        print(f"[{datetime.now()}] Iniciando Autodiagnóstico Sistêmico...")
        
        if not os.path.exists(self.evidence_csv):
            print("CSV de evidências não encontrado.")
            return
            
        promoted = 0
        total = 0
        reasons = {"GATE_SHARPE": 0, "GATE_WINRATE": 0, "GATE_PNL": 0, "COUNCIL_REJECTED": 0, "DATA_QUALITY": 0, "OTHER": 0}
        
        with open(self.evidence_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total += 1
                if row["decisao"] == "PROMOTED":
                    promoted += 1
                else:
                    just = row["justificativa"]
                    if "SHARpe" in just: reasons["GATE_SHARPE"] += 1
                    elif "WR=" in just: reasons["GATE_WINRATE"] += 1
                    elif "PnL_Anual" in just: reasons["GATE_PNL"] += 1
                    elif "COUNCIL" in just: reasons["COUNCIL_REJECTED"] += 1
                    elif "DQS" in just: reasons["DATA_QUALITY"] += 1
                    else: reasons["OTHER"] += 1
                    
        if promoted > 0:
            print(f"[{datetime.now()}] Diagnóstico Cancelado: {promoted} setups foram promovidos com sucesso.")
            return
            
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "SYSTEMIC_FAILURE_DETECTED",
            "total_variants_tested": total,
            "promoted": promoted,
            "failure_distribution": reasons,
            "root_cause_analysis": {
                "metricas_invalidas": reasons["DATA_QUALITY"] > (total * 0.1),
                "gate_errado": reasons["GATE_SHARPE"] > (total * 0.8) or reasons["GATE_PNL"] > (total * 0.8),
                "ia_ineficiente": reasons["COUNCIL_REJECTED"] > (total * 0.5),
                "dados_ruins": reasons["DATA_QUALITY"] > 0
            },
            "recommendation": "Revisar parâmetros de Capital Policy ou treinar a IA com base em dados de mercado mais ruidosos."
        }
        
        os.makedirs(os.path.dirname(self.report_path), exist_ok=True)
        with open(self.report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            
        print(f"[{datetime.now()}] ALERTA VERMELHO: 0 Setups Promovidos. Relatório Diagnóstico Gerado em {self.report_path}")
        return report

if __name__ == "__main__":
    agent = SystemicDiagnosticAgent()
    agent.run_diagnostic()
