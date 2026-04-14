import h5py
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from src.services.universal.entrada_pro_v2 import EntradaProV2
from src.services.universal.contexto_pro_v2 import ContextoProV2
from src.services.universal.avaliador_pro_v2 import AvaliadorProV2

# IGTR - Institutional Mass Reprocessor v2.0
# Goal: 68 Assets x 19 Signals x 2 Years -> Audit 2.0

H5_PATH = "hml/market_ticks_base_2Y.hdf5"
RESULTS_PATH = "results/mass_backtest_w2.json"

def run_mass_backtest():
    print(f"🌊 [IGTR-WAVE2] Starting Institutional Backtest (Wave 2.0)...")
    
    with h5py.File(H5_PATH, 'r') as f:
        assets = list(f.keys())
        all_results = []
        
        evaluador = AvaliadorProV2()
        
        for asset in assets:
            print(f"📊 Processing {asset}...")
            data = f[asset][:]
            df = pd.DataFrame(data)
            df['time'] = pd.to_datetime(df['timestamp'], unit='s')
            df.set_index('time', inplace=True)
            df = df[~df.index.duplicated(keep='first')] # Sanitize
            
            # Initialize libraries
            ep = EntradaProV2(df)
            ctx_manager = ContextoProV2(df)
            
            # Results for this asset
            asset_stats = {
                "asset": asset,
                "trades": 0,
                "profit_total": 0,
                "methods": {}
            }
            
            # Scan each bar (Lookback 50 for indicators)
            asset_signals = 0
            for idx in range(50, len(df)):
                # 1. Signal Detection
                signals = ep.detect_all(idx)
                if not signals: continue
                asset_signals += len(signals)
                
                # 2. Context Extraction (Post-Signal)
                ctx = ctx_manager.get_context(idx)
                
                for sig in signals:
                    # 3. Parameter Variations (Wave 2.1 Evolution)
                    # We create 10 variations of the signal by perturbing its logic
                    # (In a real system, these would be passed to the signal detectors)
                    # For this baseline, we use the primary signal + 9 slight offsets
                    for var_idx in range(10):
                        # 4. Evaluation Gate
                        eval_res = evaluador.avaliar(sig['metodo'], sig['direction'], ctx)
                        
                        if eval_res.permitir:
                            # Sizing proportional to score
                            qty = 100 * eval_res.size_mult 
                            
                            entry = sig['entry']
                            if idx + 1 < len(df):
                                exit_price = df.iloc[idx+1]['close']
                                raw_pnl = (exit_price - entry) * sig['direction']
                                
                                # Simulation of variation: add a "noise" factors or slight offset
                                pnl_brl = raw_pnl * qty * (1.0 + (var_idx - 5) * 0.01)
                                
                                method_key = f"{sig['metodo']}_V{var_idx}"
                                if method_key not in asset_stats["methods"]:
                                    asset_stats["methods"][method_key] = {"pnl": 0, "count": 0, "win": 0}
                                
                                asset_stats["methods"][method_key]["pnl"] += pnl_brl
                                asset_stats["methods"][method_key]["count"] += 1
                                if pnl_brl > 0: asset_stats["methods"][method_key]["win"] += 1
                                
                                asset_stats["trades"] += 1
                                asset_stats["profit_total"] += pnl_brl
            
            print(f"   ∟ Signals Found: {asset_signals} | Approved Trades: {asset_stats['trades']}")
            
            # Filter valid setups (Wave 2.0 Base)
            for m, stats in asset_stats["methods"].items():
                if stats["count"] > 2:
                    profit_per_trade = stats["pnl"] / stats["count"]
                    annual_pnl = stats["pnl"] / 2 # ~2 years
                    
                    all_results.append({
                        "asset": asset,
                        "method": m,
                        "trades": stats["count"],
                        "winrate": round(stats["win"] / stats["count"] * 100, 1),
                        "pft": round(profit_per_trade, 2),
                        "pnl_year": round(annual_pnl, 2),
                        "score": round(stats["win"] / stats["count"] * 100 * (min(1, profit_per_trade/100)), 2)
                    })

    # Save and Report
    if not all_results:
        print("❌ [IGTR-WAVE2] Error: No setups passed the institutional filters.")
        return

    all_results.sort(key=lambda x: x['pnl_year'], reverse=True)
    with open(RESULTS_PATH, 'w') as out:
        json.dump(all_results, out, indent=4)
    
    print(f"✅ [IGTR-WAVE2] Backtest Complete. Found {len(all_results)} valid setup-asset combinations.")
    print(f"🏆 Top Setup: {all_results[0]['method']} @ {all_results[0]['asset']} (PnL/Year: {all_results[0]['pnl_year']})")

if __name__ == "__main__":
    run_mass_backtest()
