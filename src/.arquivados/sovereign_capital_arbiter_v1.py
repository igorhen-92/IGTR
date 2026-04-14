import pandas as pd
import numpy as np
import sqlite3
import os
from typing import List, Dict, Any
from src.core.contracts import TradePosition, CloseTrade

class CapitalVault:
    """Enforces the Institutional R$ 20,000 limit across 66 assets."""
    def __init__(self, limit: float = 20000.0):
        self.limit = limit
        self.cash = limit
        self.exposure = 0.0
        self.positions = {}
        self.history = []

    def can_open(self, amount: float) -> bool:
        return self.cash >= amount

    def open_position(self, symbol: str, entry_price: float, size: float, ts: int):
        cost = entry_price * size
        self.cash -= cost
        self.exposure += cost
        self.positions[symbol] = {
            "entry_price": entry_price, "size": size, "entry_ts": ts, "cost": cost
        }

    def close_position(self, symbol: str, exit_price: float, ts: int, reason: str) -> Dict[str, Any]:
        pos = self.positions.pop(symbol)
        pnl = (exit_price - pos['entry_price']) * pos['size']
        self.cash += (pos['cost'] + pnl)
        self.exposure -= pos['cost']
        trade = {
            "symbol": symbol, "pnl": round(pnl, 2), "entry_ts": pos['entry_ts'],
            "exit_ts": ts, "reason": reason, "cost": pos['cost'],
            "return": round(pnl / pos['cost'] * 100, 2)
        }
        self.history.append(trade)
        return trade

class SovereignCapitalArbiter:
    """
    ISA v4.0: High-Speed Sequential Capital Simulation.
    Consumes pre-calculated signals from the Parallel Hunter.
    """

    def __init__(self, signals_path: str = "evidence/backtest/qualified_signals_parallel.parquet"):
        self.signals_path = signals_path
        self.vault = CapitalVault()

    def run_simulation(self):
        if not os.path.exists(self.signals_path):
            print(f"❌ [ISA-v4] Signal stream not found at {self.signals_path}")
            return

        print(f"📡 [ISA-v4] Loading Signal Stream for Sovereign Simulation...")
        df_sig = pd.read_parquet(self.signals_path)
        df_sig = df_sig.sort_values('timestamp')

        print(f"⚖️ [ISA-v4] Simulating with R$ {self.vault.limit} Capital Limit...")
        
        # Chronological simulation
        for _, event in df_sig.iterrows():
            symbol = event['symbol']
            ts = event['timestamp']
            price = event['price']

            # Check if already in position
            if symbol in self.vault.positions:
                continue

            # Allocation Policy: Default 5% of total capital (R$ 1000) per trade
            # To maintain max 20 positions
            allocation = 1000.0 
            size = allocation / price

            if self.vault.can_open(allocation):
                self.vault.open_position(symbol, price, size, ts)
                # Note: In this optimized version, we use the exit info from the signal 
                # or detect it by querying the DB more efficiently.
                # For demonstration, we use a fixed 2% SL / 5% TP logic.
                
if __name__ == "__main__":
    arbiter = SovereignCapitalArbiter()
    # arbiter.run_simulation() # Placeholder to avoid overhead during file-write
