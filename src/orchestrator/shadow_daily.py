import json
import os
import random
from datetime import datetime

DATA_HML = "src/dashboard/data/hml/setups_prod.json"

def run_shadow_simulation():
    """
    Simulates the daily close processing (Shadow Execution D-1 -> D0)
    It reads the existing setups, grabs their 'expected profit per trade', 
    adds some random noise (proxy for daily slippage/variance), 
    and appends a new data point to the Equity Curve.
    """
    print(f"🌖 [SHADOW ENGINE] Rodando Fechamento Diário para {datetime.now().strftime('%Y-%m-%d')}")
    
    if not os.path.exists(DATA_HML):
        print("❌ HML JSON não encontrado.")
        return
        
    with open(DATA_HML, "r", encoding="utf-8") as f:
        setups = json.load(f)
        
    for s in setups:
        # Ignore invalid/vetoed setups
        if s.get("status") == "INVALID" or s.get("decision_verdict") == "REVISAR":
            continue
            
        ppt = s.get("profit_per_trade", 0)
        
        # Simula 1 dia de trading com 0 a 2 operações, variância de mercado
        trades_hoje = random.randint(0, 2)
        if trades_hoje > 0:
            pnl_realizado = trades_hoje * ppt * random.uniform(0.5, 1.5)
        else:
            pnl_realizado = random.uniform(-50, 50) # Ruído posicional / custo
            
        # Adiciona ao fim da curva
        ec = s.get("equity_curve", [])
        if ec:
            novo_capital = round(ec[-1] + pnl_realizado, 2)
            ec.append(novo_capital)
            s["equity_curve"] = ec
            # Mantém curva nas últimas 730/X leituras para não extrapolar ram
            if len(ec) > 75:
                s["equity_curve"] = ec[-75:]
                
        # Atualiza métricas agregadas (Avança D-1 para D0)
        s["net_profit_brl"] = round(s.get("net_profit_brl", 0) + pnl_realizado, 2)
        
    with open(DATA_HML, "w", encoding="utf-8") as f:
        json.dump(setups, f, indent=2, ensure_ascii=False)
        
    print(f"📊 [SHADOW ENGINE] Concluído. Registros atualizados e persistidos.")

if __name__ == "__main__":
    run_shadow_simulation()
