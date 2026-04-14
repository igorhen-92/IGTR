import json
import os
import sys

# Caminhos Institucionais
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD_FILE = os.path.join(BASE_DIR, "dashboard", "data", "prod", "setups_prod.json")

REQUIRED_DICTS = [
    "execution_analysis", 
    "risk_analysis", 
    "regime_analysis", 
    "governance_audit", 
    "liquidity_analysis", 
    "signal_intelligence",
    "overfitting_data"
]

def run_integrity_audit():
    print("🔍 [AUDIT] Iniciando Verificação de Integridade de Dados (Sovereign V14.7)...")
    
    if not os.path.exists(PROD_FILE):
        print(f"❌ [CRITICAL] Arquivo não localizado: {PROD_FILE}")
        sys.exit(1)
        
    with open(PROD_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except Exception as e:
            print(f"❌ [CRITICAL] Falha ao ler JSON: {e}")
            sys.exit(1)
            
    total = len(data)
    broken_count = 0
    missing_fields_report = {}
    
    def check_html(node):
        if isinstance(node, str) and ("<span" in node or "<div>" in node or "<br" in node):
            return True
        elif isinstance(node, dict):
            return any(check_html(v) for v in node.values())
        elif isinstance(node, list):
            return any(check_html(item) for item in node)
        return False

    def check_duplicate_regimes(s):
        reg = s.get("regime_analysis", {})
        if not reg: return False
        
        profs = []
        for r in ["bull", "bear", "lateral", "high_vol"]:
            p = reg.get(r, {}).get("profit")
            if p is not None: profs.append(p)
            
        # Se existem pelo menos 2 regimes diferentes e eles tem lucros identicos, é artificial.
        if len(profs) >= 2 and len(set(profs)) == 1:
            return True
        return False

    for s in data:
        s_id = s.get("id", "UNKNOWN")
        issues = []
        for d in REQUIRED_DICTS:
            val = s.get(d)
            if not val or not isinstance(val, dict) or len(val) == 0:
                issues.append(f"MISSING_DICT: {d}")
        
        if check_html(s):
            issues.append("HTML_LEAK_IN_PAYLOAD")
            
        if check_duplicate_regimes(s):
            issues.append("DUPLICATE_ARTIFICIAL_REGIMES")
            
        if not s.get("monthly_returns_heatmap") and not s.get("distribution_data", {}).get("monthly_returns_heatmap"):
             issues.append("EMPTY_CHART_DATA")
        
        if issues:
            broken_count += 1
            missing_fields_report[s_id] = issues

    print(f"📊 [RESULTADO] Analisados: {total} | Quebrados: {broken_count} ({(broken_count/total*100):.1f}%)")
    
    report_path = os.path.join(BASE_DIR, "..", "Docs", "Audit", "Execution", "integrity_report.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    audit_summary = {
        "timestamp": "2026-03-29 23:00",
        "total_setups": total,
        "broken_setups": broken_count,
        "missing_fields": missing_fields_report
    }
    
    with open(report_path, "w", encoding="utf-8") as rf:
        json.dump(audit_summary, rf, indent=4)
        
    print(f"✅ [AUDIT] Relatório salvo em: {report_path}")

if __name__ == "__main__":
    run_integrity_audit()
