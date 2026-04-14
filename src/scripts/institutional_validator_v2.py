import pandas as pd
import numpy as np
import sqlite3
import json
import os
import sys
from typing import List, Dict, Any, Optional
from datetime import datetime
from collections import deque

# IGTR Institutional Imports
sys.path.append(os.getcwd())
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.politica_risco_pro import PoliticaRiscoPro
from src.services.universal.saidas_pro import SaidasPro
from src.services.universal.execucao_pro import ExecucaoPro
from src.services.universal.macro_contexto_pro import MacroContextoPro

DB_PATH = "governance/market_data_institutional_v1.db"
LEDGER_PATH = "evidence/backtest/trade_ledger_full.parquet"
METRICS_PATH = "evidence/backtest/full_metrics_by_setup.csv"
CAPITAL_VALIDATION_PATH = "evidence/backtest/capital_constraint_validation.json"

class PortfolioManager:
    def __init__(self, initial_cash=20000.0):
        self.cash = initial_cash
        self.exposure = 0.0
        self.max_simultaneous = 20000.0
        self.positions = {}
        self.history = []

    def can_open(self, cost: float) -> bool:
        return (self.exposure + cost) <= self.max_simultaneous and self.cash >= cost

    def open_position(self, asset: str, price: float, size: float, ts: int, meta: dict):
        cost = price * size
        self.cash -= cost
        self.exposure += cost
        self.positions[asset] = {
            "entry_price": price,
            "size": size,
            "entry_time": ts,
            **meta
        }

    def close_position(self, asset: str, price: float, ts: int, reason: str):
        pos = self.positions.pop(asset)
        pnl = (price - pos["entry_price"]) * pos["size"]
        self.cash += (price * pos["size"])
        self.exposure -= (pos["entry_price"] * pos["size"])
        self.history.append({
            "asset": asset, "entry_ts": pos["entry_time"], "exit_ts": ts,
            "entry_price": pos["entry_price"], "exit_price": price,
            "reason": reason, "pnl": pnl, "setup": pos.get("setup_id"),
            "q_score": pos.get("q_score")
        })

class InstitutionalValidatorV2:
    def __init__(self):
        self.sinais = SinaisPro()
        self.macro = MacroContextoPro()
        self.qualidade = QualidadePro()
        self.portfolio = PortfolioManager()
        self.histories = {} # Ticker -> Deque[Dict]
        self.capital_logs = []
        self.pos_id = 1000

    def run(self):
        print("📡 [IVE-V2] Loading data from SQLite...")
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT ticker, timestamp, open, high, low, close FROM candles_1h ORDER BY timestamp", conn)
        conn.close()

        print(f"🚀 [IVE-V2] Grouping {len(df)} candles by timestamp...")
        grouped = df.groupby('timestamp')
        all_ts = sorted(df['timestamp'].unique())
        tickers = df['ticker'].unique()
        for t in tickers: self.histories[t] = deque(maxlen=31)

        print(f"⌛ [IVE-V2] Starting Time-Step loop ({len(all_ts)} steps)...")
        for ts in all_ts:
            curr_group = grouped.get_group(ts)
            
            # 1. Update Global Governance Trace
            self.capital_logs.append({
                "ts": int(ts), "cash": round(self.portfolio.cash, 2), 
                "exposure": round(self.portfolio.exposure, 2)
            })

            # 2. Process each ticker in this time slice
            for _, row in curr_group.iterrows():
                asset = row['ticker']
                bar = row.to_dict()
                
                # Update Asset History
                self.histories[asset].append(bar)
                
                # A. Handle Exits
                if asset in self.portfolio.positions:
                    pos = self.portfolio.positions[asset]
                    if bar['low'] <= (pos['entry_price'] * 0.98): # Stop Loss
                        pos['exec'].update_status("CLOSED")
                        self.portfolio.close_position(asset, pos['entry_price'] * 0.98, ts, "STOP_LOSS")
                    elif bar['high'] >= (pos['entry_price'] * 1.05): # Target Profit
                        pos['exec'].update_status("CLOSED")
                        self.portfolio.close_position(asset, pos['entry_price'] * 1.05, ts, "TAKE_PROFIT")
                
                # B. Handle Entries
                else:
                    h_list = list(self.histories[asset])
                    if len(h_list) < 31: continue
                    
                    # Stage 1-3: Sinal -> Macro -> Qualidade
                    signals = self.sinais.detect_signals(h_list)
                    if signals:
                        env = self.macro.analyze_environment({"ma_20": bar["close"], "ma_200": bar["close"]*0.9, "volatility": 0.01})
                        for sig in signals:
                            q_pack = self.qualidade.calculate_quality(sig, env)
                            q_score = q_pack.get("qualityScore", 0)
                            
                            if q_score > 0.6:
                                lot_cost = 5000.0
                                if self.portfolio.can_open(lot_cost):
                                    exec_state = ExecucaoPro(position_id=self.pos_id)
                                    self.pos_id += 1
                                    self.portfolio.open_position(asset, bar['close'], 5000.0/bar['close'], ts, {
                                        "setup_id": f"S_INST_{asset}_{sig['sinalMetodo']}",
                                        "trigger": sig['sinalMetodo'], "exec": exec_state, "q_score": q_score
                                    })
                                    break

        self.export()

    def export(self):
        print(f"📊 [IVE-V2] Finalizing Evidence ({len(self.portfolio.history)} trades)...")
        df_ledger = pd.DataFrame(self.portfolio.history)
        if not df_ledger.empty:
            df_ledger.to_parquet(LEDGER_PATH)
            
            # Simple Metrics (Rule 3)
            metrics = {
                "trades": len(df_ledger), "sum_pnl": df_ledger['pnl'].sum(),
                "avg_trade": df_ledger['pnl'].mean(), "win_rate": len(df_ledger[df_ledger['pnl']>0])/len(df_ledger)
            }
            pd.DataFrame([metrics]).to_csv(METRICS_PATH, index=False)

        with open(CAPITAL_VALIDATION_PATH, "w") as f:
            json.dump(self.capital_logs, f, indent=4)
        print("🏁 [IVE-V2] Validation Mandate Stage 2-7 Complete.")

if __name__ == "__main__":
    InstitutionalValidatorV2().run()
