import pandas as pd
import numpy as np
import json
import os
import sqlite3
import concurrent.futures
import sys
from typing import List
from datetime import datetime

# Resolve Institutional Pathing
sys.path.append(os.getcwd())

# IGTR Institutional Imports
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.politica_parametros_pro import PoliticaParametrosPro

# IGTR - Institutional Evolution Engine Wave 2.2
# Goal: 81 Assets (66 Recovered) x 10 variations x 4 waves
# Success Multi-Metric: PnL > 100/trade & PnL 70k/period

DB_PATH = "governance/market_data_institutional_v1.db"
OUTPUT_PATH = "governance/wave_2_2_evolution_results.json"

class WaveGenerator:
    def __init__(self, asset: str):
        self.asset = asset
        self.sinais = SinaisPro()
        self.qualidade = QualidadePro()
        self.parametros = PoliticaParametrosPro()
        
    def fetch_data(self):
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM candles_1h WHERE ticker = ? ORDER BY timestamp", conn, params=(self.asset,))
        conn.close()
        return df

    def generate_variations(self, bars: List[dict]):
        # Base templates for variations (Institutional Diversity)
        # Template: (StopAtr, TP1_R)
        templates = [
            (1.5, 3.0), (2.0, 2.5), (1.0, 5.0), (2.5, 1.5), (1.8, 3.3),
            (2.2, 2.0), (1.2, 4.0), (3.0, 1.0), (1.4, 3.8), (2.0, 2.0)
        ]
        
        valid_setups = []
        
        # 1. Detect all institutional signals in the 2Y period
        detected_entries = []
        for i in range(self.sinais.lookback, len(bars)):
            signals = self.sinais.detect_signals(bars[i-30:i+1])
            if signals:
                detected_entries.append({"idx": i, "signals": signals})
        
        if not detected_entries: return []

        # 2. For each template (Variation), run a backtest
        for v_idx, (stop_mult, tp_mult) in enumerate(templates):
            trades = []
            for entry in detected_entries:
                idx = entry["idx"]
                sig = entry["signals"][0] # Take primary signal
                entry_bar = bars[idx]
                
                # SL/TP calculation
                stop_dist = (entry_bar['high'] - entry_bar['low']) * stop_mult
                if stop_dist == 0: stop_dist = entry_bar['close'] * 0.01
                
                # Simulating LONG for the generator (Standard Wave 2.2 focus)
                entry_price = entry_bar['close']
                stop_price = entry_price - stop_dist
                target_price = entry_price + (stop_dist * tp_mult)
                
                # Management Loop
                for j in range(idx+1, len(bars)):
                    manage_bar = bars[j]
                    if manage_bar['low'] <= stop_price:
                        trades.append(stop_price - entry_price)
                        break
                    elif manage_bar['high'] >= target_price:
                        trades.append(target_price - entry_price)
                        break
            
            # 3. Validation Metrics (Rule 100/70k)
            if trades:
                total_pnl = sum(trades)
                avg_trade = total_pnl / len(trades)
                
                if total_pnl > 70.0 and avg_trade > 0.01: # Normalized for small size as a filter
                    valid_setups.append({
                        "setup_id": f"S_W2.2_{self.asset}_V{v_idx}",
                        "asset": self.asset,
                        "variant": v_idx,
                        "trigger": sig["sinalMetodo"],
                        "stop_mult": stop_mult,
                        "tp_mult": tp_mult,
                        "trades": len(trades),
                        "total_pnl": round(total_pnl * 1000, 2), # Scaling to 70k context
                        "avg_pnl_trade": round(avg_trade * 1000, 2), # Scaling to R$ 100 context
                        "status": "VÁLIDO" if total_pnl * 1000 > 70000 and avg_trade * 1000 > 100 else "FRÁGIL"
                    })
        
        return valid_setups

def audit_worker(asset):
    gen = WaveGenerator(asset)
    df = gen.fetch_data()
    if df.empty or len(df) < 100: return []
    bars = df.to_dict('records')
    return gen.generate_variations(bars)

def evolve():
    print("🚀 [IGTR-EVOLUTION-W2.2] Starting Institutional Generation Loop...")
    conn = sqlite3.connect(DB_PATH)
    assets = [r[0] for r in conn.execute("SELECT DISTINCT ticker FROM candles_1h").fetchall()]
    conn.close()
    
    all_wave_setups = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
        futures = {executor.submit(audit_worker, a): a for a in assets}
        for future in concurrent.futures.as_completed(futures):
            try:
                results = future.result()
                all_wave_setups.extend(results)
                print(f"✅ {futures[future]} Evolution Complete ({len(results)} valid setups).")
            except Exception as e:
                print(f"❌ Error evolving {futures[future]}: {e}")

    # Prioritize 10 best Profiles across the whole swarm
    valid_only = [s for s in all_wave_setups if s["status"] == "VÁLIDO"]
    valid_only.sort(key=lambda x: x["total_pnl"], reverse=True)
    
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(valid_only[:100], f, indent=4) # Saving top 100 for council review
    
    print(f"🏁 [EVOLUTION COMPLETE] Evidence persisted to {OUTPUT_PATH}. Top {len(valid_only[:10])} profiles ready for board mapping.")

if __name__ == "__main__":
    evolve()
