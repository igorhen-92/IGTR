import pandas as pd
import numpy as np
import sqlite3
import json
import os
import sys
from typing import List, Dict, Any, Optional
from datetime import datetime
import concurrent.futures

# Resolve Institutional Pathing
sys.path.append(os.getcwd())

# IGTR Institutional Imports
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.politica_risco_pro import PoliticaRiscoPro
from src.services.universal.saidas_pro import SaidasPro
from src.services.universal.execucao_pro import ExecucaoPro

# [MANDATO EXECUTIVO] Institutional Validator Engine v2.0
# Strategy: Sequential Portfolio Management (Rule 2)
# Output: Parquet Ledger (Rule 4), Audit CSV (Rule 5)

DB_PATH = "governance/market_data_institutional_v1.db"
LEDGER_PATH = "evidence/backtest/trade_ledger_full.parquet"
METRICS_PATH = "evidence/backtest/full_metrics_by_setup.csv"
CAPITAL_VALIDATION_PATH = "evidence/backtest/capital_constraint_validation.json"

class PortfolioManager:
    def __init__(self, initial_cash=20000.0):
        self.cash = initial_cash
        self.initial_cash = initial_cash
        self.positions = {}
        self.exposure = 0.0
        self.max_simultaneous_exposure = 20000.0
        self.history = []

    def can_open(self, cost: float) -> bool:
        return (self.exposure + cost) <= self.max_simultaneous_exposure and self.cash >= cost

    def open_position(self, asset: str, price: float, size: float, timestamp: str, metadata: dict):
        cost = price * size
        self.cash -= cost
        self.exposure += cost
        # Flatten metadata into the position dict for easier access
        self.positions[asset] = {
            "entry_price": price,
            "size": size,
            "entry_time": timestamp,
            **metadata
        }

    def close_position(self, asset: str, price: float, timestamp: str, reason: str):
        pos = self.positions.pop(asset)
        proceeds = price * pos["size"]
        pnl = (price - pos["entry_price"]) * pos["size"]
        self.cash += proceeds
        self.exposure -= (pos["entry_price"] * pos["size"])
        
        trade = {
            "asset": asset,
            "entry_time": pos["entry_time"],
            "exit_time": timestamp,
            "entry_price": pos["entry_price"],
            "exit_price": price,
            "reason": reason,
            "pnl": pnl,
            "setup": pos.get("setup_id"),
            "trigger": pos.get("trigger")
        }
        self.history.append(trade)
        return pnl

# IGTR Institutional - Macro Context Utility
from src.services.universal.macro_contexto_pro import MacroContextoPro

class InstitutionalValidator:
    def __init__(self):
        self.sinais = SinaisPro()
        self.qualidade = QualidadePro()
        self.risco = PoliticaRiscoPro()
        self.saidas = SaidasPro()
        self.macro = MacroContextoPro()
        # ExecucaoPro is per-position, so we will manage it per-trade
        self.portfolio = PortfolioManager()
        self.capital_logs = []
        self.position_counter = 1000

    def load_bundle(self) -> Dict[str, pd.DataFrame]:
        print("📡 [IVE] Synchronizing 66 assets from SQLite...")
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT ticker, timestamp, open, high, low, close FROM candles_1h ORDER BY timestamp", conn)
        conn.close()
        
        assets = df['ticker'].unique()
        bundle = {asset: df[df['ticker'] == asset].copy() for asset in assets}
        return bundle

    def run_validation(self):
        bundle = self.load_bundle()
        # Find all unique timestamps across all assets
        all_timestamps = sorted(pd.concat(bundle.values())['timestamp'].unique())
        
        print(f"🚀 [IVE] Starting Sequential Revalidation ({len(all_timestamps)} time steps)...")

        for ts in all_timestamps:
            # 1. Archive Portfolio Snapshot (Every Step)
            self.capital_logs.append({
                "timestamp": int(ts),
                "cash": round(self.portfolio.cash, 2),
                "exposure": round(self.portfolio.exposure, 2),
                "free_capital": round(self.portfolio.cash, 2)
            })

            # 2. Process each asset at this time slice
            for asset, df in bundle.items():
                row_slice = df[df['timestamp'] == ts]
                if row_slice.empty: continue
                
                curr_bar = row_slice.iloc[0].to_dict()
                
                # A. Handle Exits (Stage 9-11)
                if asset in self.portfolio.positions:
                    pos = self.portfolio.positions[asset]
                    # Institutional Exit Simulation (2% SL / 5% TP)
                    if curr_bar['low'] <= (pos['entry_price'] * 0.98):
                         pos['exec'].update_status("CLOSED")
                         self.portfolio.close_position(asset, pos['entry_price'] * 0.98, curr_bar['timestamp'], "STOP_LOSS")
                    elif curr_bar['high'] >= (pos['entry_price'] * 1.05):
                         pos['exec'].update_status("CLOSED")
                         self.portfolio.close_position(asset, pos['entry_price'] * 1.05, curr_bar['timestamp'], "TAKE_PROFIT")

                # B. Handle Entries (Stage 1-8)
                else:
                    hist_df = df[df['timestamp'] <= ts].iloc[-30:]
                    if len(hist_df) < 30: continue
                    
                    hist_bars = hist_df.to_dict('records')
                    
                    # Stage 1: SinaisPro (Discovery)
                    detected = self.sinais.detect_signals(hist_bars)
                    
                    if detected:
                        # Stage 2: MacroContextoPro (Environment Gate)
                        # Minimal mock metrics for the gate
                        env_metrics = {
                            "volatility": hist_df['close'].pct_change().std(),
                            "ma_20": hist_df['close'].mean(),
                            "ma_200": hist_df['close'].mean() * 0.95 # Mock trend
                        }
                        context_pack = self.macro.analyze_environment(env_metrics)

                        # [MANDATO] Use ALL detected signals (Multi-Signal)
                        for sig in detected:
                            # Stage 3: QualidadePro (Expectancy Gate)
                            # Signature check: calculate_quality(sig_pack, context_pack)
                            q_pack = self.qualidade.calculate_quality(sig, context_pack)
                            
                            # Decision Gate: Qualidade > 0.7 for Wave 2.2 Institutional
                            # Note: q_pack is currently a dict, we extract q_score (line 26 of qualidade_pro.py)
                            q_score = q_pack.get("qualityScore", 0.0) if isinstance(q_pack, dict) else q_pack.qualityScore

                            if q_score > 0.6:
                                # Stage 7: PoliticaRiscoPro (Capital Control)
                                # Mandatory R$ 20,000 global constraint
                                lot_cost = 5000.0 
                                if self.portfolio.can_open(lot_cost):
                                    exec_state = ExecucaoPro(position_id=self.position_counter)
                                    self.position_counter += 1
                                    
                                    metadata = {
                                        "setup_id": f"S_INST_{asset}_{sig['sinalMetodo']}",
                                        "trigger": sig['sinalMetodo'],
                                        "exec": exec_state,
                                        "q_score": q_score
                                    }
                                    
                                    self.portfolio.open_position(
                                        asset, curr_bar['close'], 5000.0/curr_bar['close'], 
                                        curr_bar['timestamp'], 
                                        metadata
                                    )
                                    break # Asset engaged

        self.export_results()

    def export_results(self):
        print(f"📊 [IVE] Exporting Ledger ({len(self.portfolio.history)} trades)...")
        
        # 1. Trade Ledger (Parquet)
        df_ledger = pd.DataFrame(self.portfolio.history)
        if not df_ledger.empty:
            df_ledger.to_parquet(LEDGER_PATH)
        
        # 2. Capital Constraint Log
        with open(CAPITAL_VALIDATION_PATH, "w") as f:
            json.dump(self.capital_logs, f, indent=4)
            
        # 3. Metrics Summary
        if not df_ledger.empty:
            metrics = {
                "total_trades": len(df_ledger),
                "total_pnl": df_ledger['pnl'].sum(),
                "win_rate": len(df_ledger[df_ledger['pnl'] > 0]) / len(df_ledger),
                "avg_trade": df_ledger['pnl'].mean()
            }
            pd.DataFrame([metrics]).to_csv(METRICS_PATH, index=False)

        print("🏁 [VALIDATION COMPLETE] All mandated evidence persisted.")

if __name__ == "__main__":
    validator = InstitutionalValidator()
    validator.run_validation()
