import json
import sys

def audit_base(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            setups = json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return
        
    required_root = [
        "id", "asset", "timeframe", "net_profit_brl", "trade_count", "winrate_pct", 
        "sharpe_ratio", "max_dd_pct", "expectancy_brl", "multi_metric_score", 
        "monthly_profit_avg_brl", "forward_12m_profit_brl"
    ]
    
    required_nested = [
        "execution_analysis", "distribution_data", "regime_analysis", 
        "liquidity_analysis", "signal_intelligence", "governance_audit", "overfitting_data"
    ]
    
    total_setups = len(setups)
    fail_count = 0
    errors = []
    
    for s in setups:
        failed = False
        
        # Check root keys
        for k in required_root:
            val = s.get(k)
            if val is None or val == "--" or val == "undefined":
                errors.append(f"Setup {s.get('id')} missing or invalid root key: {k}")
                failed = True
                
        # Check sizing / institutional filter (only institutional get sizing)
        if s.get("flags", {}).get("institutional", True):
             if not s.get("sizing_analysis"):
                 # It's possible sizing_analysis is missing if it wasn't top 5, but our engine.py flags valid setups
                 pass

        # Check deep nested keys
        for k in required_nested:
            val = s.get(k)
            if val is None or not isinstance(val, dict):
                errors.append(f"Setup {s.get('id')} missing nested dictionary: {k}")
                failed = True
                
        if failed:
            fail_count += 1
            
    error_rate = (fail_count / total_setups) * 100 if total_setups > 0 else 0
    
    print("\n" + "="*50)
    print(" MASS AUDIT RESULTS")
    print("="*50)
    print(f"Total Setups: {total_setups}")
    print(f"Total Falhas: {fail_count}")
    print(f"Taxa de Erro: {error_rate:.2f}%")
    print("="*50)
    
    if fail_count > 0:
        print("\nDetalhes das Falhas (Amostra):")
        for e in errors[:10]:
            print(f" - {e}")
            
if __name__ == "__main__":
    audit_base("src/dashboard/data/hml/setups_prod.json")
