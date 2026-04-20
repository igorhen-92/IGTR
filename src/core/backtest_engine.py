
import json
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from src.core.trade_metrics_compiler import TradeMetricsCompiler

class BacktestExecutionEngine:
    """
    IGTR Hard Reality Backtest Engine.
    Executes candle-by-candle logic using market_bars data.
    """
    
    def __init__(self, db: SovereignDatabaseManager = None):
        self.db = db or SovereignDatabaseManager()
        
    def run_backtest(self, setup_version: Dict[str, Any], instrument_ticker: str, timeframe: str = "D") -> Dict[str, Any]:
        """
        Executa o backtest real para um setup e ativo.
        """
        print(f"[BACKTEST] Executando Real Reality p/ {instrument_ticker}...")
        
        # 1. Fetch Data
        df = self._fetch_history(instrument_ticker, timeframe)
        if df.empty:
            return {"error": "Dados insuficientes para backtest real."}
            
        # 2. Split IS / OOS (80/20)
        split_idx = int(len(df) * 0.8)
        is_df = df.iloc[:split_idx]
        oos_df = df.iloc[split_idx:]
        
        # 3. Simulate Trades
        rules = setup_version.get("rules_json", {})
        is_trades = self._simulate_trades(is_df, rules)
        oos_trades = self._simulate_trades(oos_df, rules)
        
        # 4. Compile Metrics
        results = TradeMetricsCompiler.compile_is_oos(is_trades, oos_trades)
        
        return {
            "instrument": instrument_ticker,
            "is_count": len(is_trades),
            "oos_count": len(oos_trades),
            "results": results,
            "period": f"{df['time'].min()} ate {df['time'].max()}"
        }

    def _fetch_history(self, ticker: str, timeframe: str) -> pd.DataFrame:
        session = self.db.get_session()
        query = text("""
            SELECT b.time, b.open, b.high, b.low, b.close, b.volume
            FROM market_bars b
            JOIN instruments i ON b.instrument_id = i.id
            WHERE i.ticker = :ticker AND b.timeframe = :tf
            ORDER BY b.time ASC
        """)
        try:
            result = session.execute(query, {"ticker": ticker, "tf": timeframe})
            df = pd.DataFrame(result.fetchall(), columns=["time", "open", "high", "low", "close", "volume"])
            return df
        finally:
            session.close()

    def _simulate_trades(self, df: pd.DataFrame, rules: Dict) -> List[Dict]:
        """
        Lógica Candle-a-Candle Simplificada (Step 3 e 4).
        """
        trades = []
        in_position = False
        entry_price = 0
        entry_time = None
        
        tp_pct = rules.get("tp_pct", 0.05)
        sl_pct = rules.get("sl_pct", 0.03)
        
        # Exemplo Simples de Cruzamento de média ou Breakout (Mock de lógica real)
        # Em produção, aqui leríamos a 'logic_function' do setup
        for i in range(1, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]
            
            if not in_position:
                # Gatilho de Compra (Ex: Close > High Anterior - Breakout)
                if row["close"] > prev_row["high"]:
                    in_position = True
                    entry_price = float(row["close"])
                    entry_time = row.get("time", row.get("timestamp"))
            else:
                # Verificação de Saída (TP/SL)
                close = float(row["close"])
                pnl_pct = (close - entry_price) / entry_price
                
                exit_signal = False
                if pnl_pct >= tp_pct: exit_signal = True
                elif pnl_pct <= -sl_pct: exit_signal = True
                
                if exit_signal:
                    trades.append({
                        "pnl_brl": round(entry_price * 100 * pnl_pct, 2), # 100 cotas fixa
                        "entry_time": str(entry_time),
                        "exit_time": str(row.get("time", row.get("timestamp"))),
                        "pnl_pct": round(pnl_pct * 100, 2)
                    })
                    in_position = False
                    
        return trades
