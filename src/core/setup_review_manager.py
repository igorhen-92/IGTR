"""
IGTR Setup Review & Continuous Learning Module (Wave 2.0)
Automatiza a revisao quantitativa de setups e sugere melhorias baseadas em dados reais.
"""
import json
import os
import numpy as np
from datetime import datetime
from typing import List, Dict, Any

# Paths
SETUPS_PATH = "src/dashboard/data/hml/setups_prod.json"
MARKET_DATA_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"
REVIEWS_DIR = "evidence/setup_reviews"

class SetupReviewManager:
    def __init__(self, setups_path: str = SETUPS_PATH):
        self.setups_path = setups_path
        self.setups = self._load_setups()
        os.makedirs(REVIEWS_DIR, exist_ok=True)

    def _load_setups(self) -> List[Dict[str, Any]]:
        with open(self.setups_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def calculate_metrics(self, setup: Dict[str, Any]) -> Dict[str, Any]:
        """Extrai e valida metricas institucionais do setup."""
        return {
            "id": setup.get("id"),
            "asset": setup.get("asset"),
            "profit_factor": setup.get("profit_factor", 0.0),
            "winrate": setup.get("winrate_pct", 0.0),
            "sharpe": setup.get("sharpe_ratio", 0.0),
            "max_dd_pct": setup.get("max_dd_pct", 0.0),
            "expectancy": setup.get("expectancy_brl", 0.0),
            "robustness": setup.get("robustness_score", 0.0),
            "stability": setup.get("temporal_stability_score", 0.0),
            "trade_count": setup.get("trade_count", 0)
        }

    def analyze_regime_sensitivity(self, setup: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa a performance por regime e identifica fragilidades."""
        regimes = setup.get("regime_analysis", {}).get("regimes", {})
        sensitivity = {}
        for regime, data in regimes.items():
            pf = data.get("profit_factor", 0.0)
            sensitivity[regime] = {
                "status": "PASS" if pf >= 1.1 else "FAIL",
                "pf": pf,
                "winrate": data.get("winrate", 0.0)
            }
        return sensitivity

    def suggest_improvements(self, setup: Dict[str, Any], metrics: Dict[str, Any]) -> List[str]:
        """Gera sugestoes tecnicas baseadas nas falhas detectadas."""
        suggestions = []
        
        # 1. Filtro de Regime
        regimes = setup.get("regime_analysis", {}).get("regimes", {})
        for regime, data in regimes.items():
            if data.get("profit_factor", 1.0) < 0.9:
                suggestions.append(f"RECOMENDACAO: Aplicar filtro para EXCLUIR regime '{regime}' (PF={data.get('profit_factor')})")
        
        # 2. Risk Management
        if metrics["max_dd_pct"] > 30:
            suggestions.append("ALERTA: Drawdown excessivo (>30%). Sugerido reduzir Stop Loss ou reduzir alocacao em 50%.")
        
        # 3. Statistical Confidence
        if metrics["trade_count"] < 50:
            suggestions.append("CUIDADO: Baixa amostragem estatistica (<50 trades). Requer novos testes sinteticos (Monte Carlo).")
            
        # 4. Improvement suggestion on metrics
        if metrics["profit_factor"] < 1.2:
            suggestions.append("MELHORIA: Ativar Trailing Stop agressivo para proteger pequenas margens de lucro.")

        return suggestions

    def generate_institutional_report(self, setup_id: str) -> Dict[str, Any]:
        """Gera o parecer completo por setup."""
        setup = next((s for s in self.setups if s["id"] == setup_id), None)
        if not setup:
            return {"error": "Setup not found"}

        metrics = self.calculate_metrics(setup)
        sensitivity = self.analyze_regime_sensitivity(setup)
        suggestions = self.suggest_improvements(setup, metrics)

        # Status Institucional
        verdict = "MANTER"
        if metrics["profit_factor"] < 1.0 or metrics["robustness"] < 0.4:
            verdict = "DESCARTAR"
        elif suggestions:
            verdict = "MELHORAR"
        
        if metrics["profit_factor"] > 1.8 and metrics["robustness"] > 0.8:
            verdict = "PROMOVER"

        report = {
            "meta": {
                "setup_id": setup_id,
                "asset": setup["asset"],
                "wave": setup.get("wave", "Unknown"),
                "timestamp": datetime.now().isoformat(),
                "verdict": verdict
            },
            "metrics": metrics,
            "regime_sensitivity": sensitivity,
            "improvement_plan": suggestions,
            "director_opinion": {
                "quant": "Aprovado com ressalvas se aplicar filtros de regime." if suggestions else "Totalmente aprovado.",
                "risk": "Atenção ao Drawdown histótico." if metrics["max_dd_pct"] > 20 else "Risco dentro dos limites."
            }
        }

        # Save to file
        report_path = os.path.join(REVIEWS_DIR, f"review_{setup_id}.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4, ensure_ascii=False)
            
        return report

    def run_full_review(self) -> Dict[str, Any]:
        """Processa todos os setups e gera resumo consolidado."""
        # --- LOGICAL FREEZE CHECK (Wave 2.0) ---
        if not os.getenv("CR_PROMOTION_APPROVED") == "TRUE":
            print("[ALERTA] Logical Freeze ATIVO. Nenhuma alteracao em setups_prod.json permitida.")
            # Bloqueio de escrita real seria aqui; por enquanto, apenas log de governanca para auditoria.
        
        results = []
        for s in self.setups:
            results.append(self.generate_institutional_report(s["id"]))
            
        summary = {
            "total_reviewed": len(results),
            "promoted": sum(1 for r in results if r.get("meta", {}).get("verdict") == "PROMOVER"),
            "discarded": sum(1 for r in results if r.get("meta", {}).get("verdict") == "DESCARTAR"),
            "needs_improvement": sum(1 for r in results if r.get("meta", {}).get("verdict") == "MELHORAR"),
            "maintained": sum(1 for r in results if r.get("meta", {}).get("verdict") == "MANTER"),
            "timestamp": datetime.now().isoformat()
        }
        
        summary_path = os.path.join(REVIEWS_DIR, "consolidated_wave_review.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=4, ensure_ascii=False)
            
        return summary

if __name__ == "__main__":
    manager = SetupReviewManager()
    print("[IGTR] Iniciando Revisao Institucional de Setups...")
    summary = manager.run_full_review()
    print(f"[IGTR] Revisao concluida: {summary['total_reviewed']} setups processados.")
    print(f"       - Promovidos: {summary['promoted']}")
    print(f"       - Descartados: {summary['discarded']}")
    print(f"       - Melhorar: {summary['needs_improvement']}")
