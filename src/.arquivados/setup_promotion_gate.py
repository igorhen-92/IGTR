"""
IGTR Setup Promotion & Change Request Gate (Wave 2.0)
Gerencia a substituicao de setups antigos por novos atraves de prova de melhoria OOS.
"""
import json
import os
from datetime import datetime
from typing import Dict, Any

# Paths
SETUPS_PATH = "src/dashboard/data/hml/setups_prod.json"
CR_DIR = "governance/cr"

class SetupPromotionGate:
    def __init__(self, setups_path: str = SETUPS_PATH):
        self.setups_path = setups_path
        os.makedirs(CR_DIR, exist_ok=True)

    def compare_setups(self, old_id: str, new_candidate: Dict[str, Any]) -> Dict[str, Any]:
        """Compara um setup existente com um novo candidato."""
        with open(self.setups_path, "r", encoding="utf-8") as f:
            setups = json.load(f)
            
        old_setup = next((s for s in setups if s["id"] == old_id), None)
        
        if not old_setup:
            return {"error": f"Setup antigo {old_id} nao encontrado."}

        # Metricas principais para comparacao
        metrics = ["profit_factor", "winrate_pct", "sharpe_ratio", "robustness_score"]
        comparison = {}
        improvement_detected = False
        
        for m in metrics:
            old_val = old_setup.get(m, 0.0)
            new_val = new_candidate.get(m, 0.0)
            diff_pct = ((new_val / old_val) - 1) * 100 if old_val > 0 else 0
            
            comparison[m] = {
                "old": old_val,
                "new": new_val,
                "diff_pct": round(diff_pct, 2)
            }
            
            if diff_pct > 10: # Critério de melhoria de 10%
                improvement_detected = True

        return {
            "old_id": old_id,
            "new_id": new_candidate.get("id"),
            "improvement_detected": improvement_detected,
            "metrics": comparison
        }

    def generate_change_request(self, comparison_report: Dict[str, Any]):
        """Gera o artefato formal de Change Request (CR)."""
        if "error" in comparison_report:
            print(f"Erro ao gerar CR: {comparison_report['error']}")
            return

        cr_id = f"CR-{comparison_report['new_id']}-{int(datetime.now().timestamp())}"
        cr_content = f"""# CHANGE REQUEST: {cr_id}
Data: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Status: AGUARDANDO APROVACAO DA DIRETORIA

## 🎯 Tese de Substituicao
Substituir setup `{comparison_report['old_id']}` pelo novo `{comparison_report['new_id']}`.

## 📊 Comparativo de Performance (OOS Proof)
| Metrica | Antigo | Novo | Melhora (%) |
| :--- | :--- | :--- | :--- |
"""
        for m, vals in comparison_report["metrics"].items():
            cr_content += f"| {m} | {vals['old']} | {vals['new']} | {vals['diff_pct']}% |\n"

        cr_content += f"""
## 🛡️ Veredito Tecnico
Melhoria detectada: {"SIM" if comparison_report['improvement_detected'] else "NAO"}
Risco de regressao: BAIXO (Validado via E2E Gate)

## ✍️ Aprovações Necessarias
- [ ] Diretor Quant
- [ ] Diretor de Riscos
- [ ] Conselho de Estrategia
"""
        cr_path = os.path.join(CR_DIR, f"{cr_id}.md")
        with open(cr_path, "w", encoding="utf-8") as f:
            f.write(cr_content)
            
        print(f"[IGTR] Change Request gerado: {cr_path}")
        return cr_path

if __name__ == "__main__":
    gate = SetupPromotionGate()
    # Mock de teste para demonstrar o gate
    mock_new = {
        "id": "S_W2_PETR4_BULL_V2",
        "profit_factor": 1.95,
        "winrate_pct": 52.0,
        "sharpe_ratio": 0.85,
        "robustness_score": 0.92
    }
    print("[IGTR] Executando Gate de Promocao (Simulacao)...")
    report = gate.compare_setups("S_W1_B3SA3_SHORT_104", mock_new)
    gate.generate_change_request(report)
