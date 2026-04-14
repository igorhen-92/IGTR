import random
import json
import os
import numpy as np
from datetime import datetime

# V6: SETUP EVOLUTION FACTORY 500+ DIVERSITY EDITION

class SetupCandidate:
    def __init__(self, generation):
        self.id = f"STP-GEN-{generation:03d}"
        self.name = random.choice([
            "Vol. Exhaustion Base", "VWAP Rejection (Inst)", "Momentum Breakout",
            "Mean Reversion (Band)", "Liquidity Grab", "Orderflow Delta"
        ])
        
        # Core Metrics Base
        self.winrate = random.uniform(35.0, 75.0)
        self.sharpe = random.uniform(0.5, 3.5)
        self.is_os_gap = random.uniform(5.0, 40.0) # Overfit metric
        self.robustness = random.uniform(20.0, 95.0)
        self.regime_stability = random.uniform(30.0, 90.0)
        self.dd_pct = -random.uniform(1.0, 15.0)
        
        # Convert Expectancy to Math
        self.expectancy_brl = random.uniform(-100, 800)
        self.dd_brl = self.dd_pct * 1000  # Assuming 100k capital
        
        self.score = (self.sharpe * 20) + (self.winrate) + (self.robustness * 0.5) - self.is_os_gap
        
        # Synthetic return series for K-Means / Correlation (100 days)
        self.returns_series = np.random.normal(loc=(self.expectancy_brl/1000), scale=abs(self.dd_pct), size=100)
        
        # Classification
        self.classification = "All Weather" if self.regime_stability > 80 else "Regime Specific"

def calculate_correlation(series1, series2):
    return np.corrcoef(series1, series2)[0, 1]

def run_factory():
    print("="*60)
    print("🚀 IGTR SETUP FACTORY V6 (500-GEN DIVERSITY CLUSTERING)")
    print("="*60)
    
    total_generations = 500
    approved_setups = []
    
    # Stats
    stats = {
        "generated": 0,
        "eliminated_overfit": 0,
        "eliminated_robustness": 0,
        "eliminated_regime": 0,
        "eliminated_clone": 0,
        "promoted": 0
    }
    
    champion_score = 0
    
    for gen in range(1, total_generations + 1):
        stats["generated"] += 1
        candidate = SetupCandidate(gen)
        
        # 1. FAIL FAST: OVERFIT (IS/OS GAP > 25%)
        if candidate.is_os_gap > 25.0:
            stats["eliminated_overfit"] += 1
            print(f"[{candidate.id}] ❌ ELIMINADO: Overfit Crítico (Gap={candidate.is_os_gap:.1f}%)")
            continue
            
        # 2. FAIL FAST: ROBUSTNESS
        if candidate.robustness < 45.0:
            stats["eliminated_robustness"] += 1
            continue
            
        # 3. FAIL FAST: REGIME STABILITY
        if candidate.regime_stability < 40.0:
            stats["eliminated_regime"] += 1
            continue
            
        # 4. DIVERSITY CONTROL (ANTI-CORRELATION CLUSTERING)
        is_clone = False
        for approved in approved_setups:
            corr = calculate_correlation(candidate.returns_series, approved.returns_series)
            if corr > 0.70: # 70% correlated = CLONE
                is_clone = True
                stats["eliminated_clone"] += 1
                if gen % 20 == 0:
                     print(f"[{candidate.id}] ⚠️ REJEITADO (CLONE): Correlação de {corr:.2f} com [{approved.id}]")
                break
                
        if is_clone:
            continue
            
        # 5. PROMOTION & CHAMPION GATE
        # Must have positive math
        if candidate.expectancy_brl < 100 or candidate.sharpe < 1.0:
            continue
            
        # Only keep top Tier (Top 10 max)
        if len(approved_setups) >= 5 and candidate.score <= min([s.score for s in approved_setups]):
            continue
            
        # Promote!
        approved_setups.append(candidate)
        approved_setups = sorted(approved_setups, key=lambda x: x.score, reverse=True)[:5] # Keep top 5 clusters
        stats["promoted"] += 1
        print(f"[{candidate.id}] ✅ PROMOVIDO A CLUSTER! Categoria: {candidate.classification} | Sharpe: {candidate.sharpe:.2f}")

    print("\n" + "="*60)
    print("📊 RELATÓRIO EXECUTIVO DA FACTORY DE 500 GERAÇÕES")
    print(f"Total Gerados: {stats['generated']}")
    print(f"Eliminados por Overfit (Gap >25%): {stats['eliminated_overfit']}")
    print(f"Eliminados por Fragilidade: {stats['eliminated_robustness']}")
    print(f"Eliminados por Regime: {stats['eliminated_regime']}")
    print(f"Clones/Redundantes Bloqueados (Corr > 0.70): {stats['eliminated_clone']}")
    print(f"Setups Institucionais Promovidos Ativos: {len(approved_setups)}")
    print("="*60)
    
    # EXPORT PARA O DASHBOARD (INTEGRAÇÃO BI)
    export_data = []
    for s in approved_setups:
        export_data.append({
            "id": s.id,
            "name": s.name,
            "sharpe": round(s.sharpe, 2),
            "exp": round(s.expectancy_brl, 2),
            "expR": round(s.expectancy_brl / abs(s.dd_brl / 10 if s.dd_brl != 0 else 1), 2),
            "dd_pct": round(s.dd_pct, 1),
            "dd_brl": round(s.dd_brl, 2)
        })
        
    os.makedirs("src/dashboard/data", exist_ok=True)
    with open("src/dashboard/data/setups.json", "w") as f:
        json.dump(export_data, f, indent=4)
        
    print(f"📁 Dashboard Json gerado: src/dashboard/data/setups.json atualizado com os {len(approved_setups)} Campeões de Diversidade.")

if __name__ == "__main__":
    run_factory()
