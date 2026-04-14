import json
import sys
import os
from datetime import datetime, timedelta

def audit_database(file_path):
    print(f"🏛️ INICIANDO AUDITORIA DE INTEGRIDADE INSTITUCIONAL (IGTR V14.8-ELITE)...")
    if not os.path.exists(file_path):
        print(f"❌ ERROR: Arquivo {file_path} não encontrado.")
        sys.exit(1)

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    total = len(data)
    errors = []
    
    # Board Mandatory Window (730 D-1)
    d1 = datetime.now() - timedelta(days=1)
    target_window = "730 dias (D-731 ate D-1)"

    for s in data:
        sid = s.get("id", "UNKNOWN")
        
        # 1. Zero N/A Check
        critical_keys = [
            "net_profit_brl", "monthly_profit_avg_brl", "monthly_profit_median_brl",
            "monthly_volatility_pct", "multi_metric_score", "sharpe_ratio", 
            "robustness_score", "equity_curve", "drawdown_curve", "equity_curve_dates"
        ]
        for k in critical_keys:
            val = s.get(k)
            if val is None or val == "" or val == "--" or (isinstance(val, list) and not val):
                errors.append(f"[{sid}] CRITICAL NULL: Campo '{k}' está vazio ou indefinido.")

        # 2. Window Check (730 D-1)
        if s.get("backtest_period") != target_window:
            errors.append(f"[{sid}] WINDOW ERROR: Janela '{s.get('backtest_period')}' fora do padrão 730 D-1.")

        # 3. Economic Baseline (R$ 5k/month)
        if s.get("monthly_profit_avg_brl", 0) < 5000:
            if s.get("decision_verdict") == "APTO":
                errors.append(f"[{sid}] ECON ERROR: Setup APTO com lucro R$ {s.get('monthly_profit_avg_brl')} < R$ 5.000.")

    if errors:
        print(f"\n❌ AUDITORIA REPROVADA: {len(errors)} falhas críticas detectadas.")
        for e in errors[:10]: # Top 10 errors
            print(f"  - {e}")
        if len(errors) > 10: print(f"  ... e mais {len(errors)-10} erros.")
        sys.exit(1)
    else:
        print(f"\n✅ AUDITORIA APROVADA: 100% de integridade em {total} setups.")
        print(f"   Status: SOBERANO (REC3-REG-001)")
        sys.exit(0)

if __name__ == "__main__":
    path = "src/dashboard/data/prod/setups_prod.json"
    audit_database(path)
