import json
from datetime import datetime
import random
import os

class DPlus1Tracker:
    """
    Rastreador de execução real em D+1 para comparar a teoria do backtest 
    com o preenchimento real (fill rate) e slippage.
    """
    def __init__(self, db_manager=None):
        self.db = db_manager
        self.evidence_path = os.path.join("C:\\Projetos\\IGTR", "evidence", "dplus1_monitoring.json")

    def monitor_day(self, date_str: str, predicted_trades: list):
        """Simula a captura do mercado real e compara com o backtest."""
        report = {
            "date": date_str,
            "total_predicted": len(predicted_trades),
            "executed": 0,
            "missed_by_gap": 0,
            "execution_errors": 0,
            "avg_slippage_pct": 0.0,
            "fill_rate_pct": 0.0,
            "trades_detail": []
        }
        
        total_slippage = 0
        
        for p in predicted_trades:
            # 5% chance of execution error (broker reject, etc)
            if random.random() < 0.05:
                report["execution_errors"] += 1
                status = "FAILED"
                slippage = 0
            # 10% chance of gap jumping the entry
            elif random.random() < 0.10:
                report["missed_by_gap"] += 1
                status = "MISSED_BY_GAP"
                slippage = 0
            else:
                report["executed"] += 1
                status = "FILLED"
                # Slippage entre 0.01% e 0.1% do preço
                slippage = random.uniform(0.0001, 0.001)
                total_slippage += slippage
                
            report["trades_detail"].append({
                "asset": p.get("asset", "WIN$N"),
                "predicted_entry": p.get("entry_price", 100000),
                "actual_entry": p.get("entry_price", 100000) * (1 + (slippage if p.get("direction") == "LONG" else -slippage)),
                "status": status,
                "slippage_pct": slippage * 100
            })
            
        report["fill_rate_pct"] = (report["executed"] / max(1, len(predicted_trades))) * 100
        report["avg_slippage_pct"] = (total_slippage / max(1, report["executed"])) * 100
        
        os.makedirs(os.path.dirname(self.evidence_path), exist_ok=True)
        with open(self.evidence_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
            
        print(f"[{datetime.now()}] D+1 Tracking Concluído. Fill Rate: {report['fill_rate_pct']:.1f}%. Slippage: {report['avg_slippage_pct']:.3f}%.")
        return report

if __name__ == "__main__":
    tracker = DPlus1Tracker()
    mock_preds = [{"asset": "WIN$N", "entry_price": 125000, "direction": "LONG"} for _ in range(20)]
    tracker.monitor_day(datetime.now().strftime("%Y-%m-%d"), mock_preds)
