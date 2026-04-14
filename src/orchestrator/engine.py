import json
import os
import sys
from risk_manager import allocate_capital_to_top5

DATA_HML = "src/dashboard/data/hml/setups_prod.json"

def calculate_multi_score(s):
    # Weighting metrics - This is the official Sovereign Engine equation
    try:
        score = (
            (s.get("sharpe_ratio", 0) * 0.20 * 10) +
            (s.get("profit_factor", 1.0) * 0.15 * 10) +
            (s.get("winrate_pct", 50) * 0.15 * 0.5) +
            (s.get("robustness_score", 50) * 0.10) -
            (s.get("max_dd_pct", 1.0) * 0.20 * 5)
        )
        return round(max(0.0, score), 2)
    except Exception as e:
        return 0.0

def DATA_COMPLETENESS_VALIDATOR(s):
    required_dicts = [
        "execution_analysis", "distribution_data", "regime_analysis",
        "liquidity_analysis", "signal_intelligence", "governance_audit",
        "overfitting_data"
    ]
    for rd in required_dicts:
        if rd not in s or not isinstance(s[rd], dict) or len(s[rd]) == 0:
            return False
            
    dist = s.get("distribution_data", {})
    if not dist.get("pnl_histogram") or not dist.get("monthly_returns_heatmap") or not dist.get("regime_boxplot"):
        return False
        
    return True

def run_orchestrator():
    print(f"🚀 Iniciando BACKTEST_AND_METRICS_ORCHESTRATOR_V1 (PID: {os.getpid()})")
    print("----------------------------------------------------------------------")
    
    if not os.path.exists(DATA_HML):
        print(f"❌ Erro Crítico: Base dados {DATA_HML} não encontrada.")
        sys.exit(1)
        
    with open(DATA_HML, "r", encoding="utf-8") as f:
        setups = json.load(f)
        
    valid_setups = []
    invalid_count = 0
    missing_data_count = 0
    
    # Passo 1 a 6: Integridade, Limpeza e Recálculo Básico
    for s in setups:
        # Check completude
        if not s.get("monthly_profit_avg_brl") or not s.get("equity_curve"):
            invalid_count += 1
            s["status"] = "INVALID"
            continue
            
        # Hard fail se dados profundos/estatísticos não existem
        if not DATA_COMPLETENESS_VALIDATOR(s):
            missing_data_count += 1
            continue
            
        # Baseline de R$ 5.000 / mes mandatória
        if s["monthly_profit_avg_brl"] < 5000:
            invalid_count += 1
            s["decision_verdict"] = "REVISAR"
            s.setdefault("vetoes", []).append("VET-ECON-OP: Caiu abaixo do Baseline Mensal no runtime do Orchestrator")
            
        # Recálculo de Score Blindado
        s["multi_metric_score"] = calculate_multi_score(s)
        
        # Correção da janela (Backtest 730 D-1)
        if not s.get("backtest_period"):
            s["backtest_period"] = "730 dias (D-731 ate D-1)"
            
        valid_setups.append(s)
        
    # Agrupamento para Lógica de Capital (Top 5 por Ativo + TF)
    groups = {}
    for s in valid_setups:
        key = f"{s['asset']}_{s['timeframe']}"
        if key not in groups:
            groups[key] = []
        groups[key].append(s)
        
    final_processed = []
    
    # Passo 7 a 9: Ordenação, Top 5 Filter, Capital de 15k, Projeção 12m
    for key, group in groups.items():
        # Order by Multi-Metric Score descending
        group.sort(key=lambda x: x.get("multi_metric_score", 0), reverse=True)
        # Corta no TOP 5
        top5 = group[:5]
        
        # Aloca Capital respeitando R$ 20.000 totais do grupo
        top5 = allocate_capital_to_top5(top5)
        
        final_processed.extend(top5)
        
        # Os que não são top5 ficam salvos mas perdem a flag de "institucional" para não poluir
        discarded = group[5:]
        for ds in discarded:
            ds["flags"]["institutional"] = False
            final_processed.append(ds)

    print(f"✅ Processamento Concluído.")
    print(f"📊 Total Setups Lidos: {len(setups)}")
    print(f"❌ Setups Inválidos Removidos/Vetados: {invalid_count}")
    print(f"🚫 Setups Expurgados por Falta de Dados (Zero Tolerance): {missing_data_count}")
    print(f"🏆 Setups Institucionais Ativos (Top 5s alocados): {len([s for s in final_processed if s.get('sizing_analysis')])}")

    # Salva HML finalizada (Pronto para consumo do Dashboard)
    with open(DATA_HML, "w", encoding="utf-8") as f:
        json.dump(final_processed, f, indent=2, ensure_ascii=False)
        
if __name__ == "__main__":
    run_orchestrator()
