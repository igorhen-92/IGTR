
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
        Lógica Algorítmica Real sem Mocks (Vetorização Parcial / Itertuples).
        Inclui Capital Rules, Teto de Reinvestimento e Slippage Stress (+3 bps).
        """
        if df.empty or len(df) < 50:
            return []
            
        # 1. Pré-computação de Indicadores Dinâmicos (Evita cálculo iterativo)
        # Os parametros vêm do 'rules' injetados pela IA/Grid Search.
        sma_fast_period = max(2, int(rules.get("sma_fast", 9)))
        sma_slow_period = max(5, int(rules.get("sma_slow", 21)))
        
        # Copia para evitar warning
        df_calc = df.copy()
        df_calc["sma_fast"] = df_calc["close"].rolling(window=sma_fast_period).mean()
        df_calc["sma_slow"] = df_calc["close"].rolling(window=sma_slow_period).mean()
        
        # 2. Geração de Sinais de Forma Vetorizada
        import numpy as np
        df_calc["signal"] = np.where(df_calc["sma_fast"] > df_calc["sma_slow"], 1, -1)
        df_calc["signal_shift"] = df_calc["signal"].shift(1)
        
        # 1 significa cruzamento pra cima (Buy)
        df_calc["crossover"] = np.where((df_calc["signal"] == 1) & (df_calc["signal_shift"] == -1), 1, 0)
        
        # 3. Simulação Rápida (Itertuples é ~50x mais rápido que iterrows)
        trades = []
        in_position = False
        entry_price = 0.0
        entry_time = None
        
        tp_pct = float(rules.get("tp_pct", 0.05))
        sl_pct = float(rules.get("sl_pct", 0.03))
        
        # Capital Rules
        initial_capital = float(rules.get("initial_capital", 15000.0))
        reinvestment_ceiling = float(rules.get("reinvestment_ceiling", 15000.0))
        current_capital = initial_capital
        slippage_bps = 0.0003 # 3 bps penalty on entry and exit
        
        close_idx = df_calc.columns.get_loc("close") + 1
        cross_idx = df_calc.columns.get_loc("crossover") + 1
        time_idx = df_calc.columns.get_loc("time") + 1 if "time" in df_calc.columns else 0
        
        for row in df_calc.itertuples():
            close = float(row[close_idx])
            t_str = str(row[time_idx]) if time_idx > 0 else ""
            
            if not in_position:
                if row[cross_idx] == 1: # Sinal de Compra
                    in_position = True
                    # Slippage applied on entry (buy higher)
                    entry_price = close * (1 + slippage_bps)
                    entry_time = t_str
            else:
                # Slippage applied on exit (sell lower)
                effective_close = close * (1 - slippage_bps)
                pnl_pct = (effective_close - entry_price) / entry_price
                if pnl_pct >= tp_pct or pnl_pct <= -sl_pct:
                    # Dynamic Sizing limited by reinvestment ceiling
                    allocated_capital = min(current_capital, reinvestment_ceiling)
                    pnl_brl = allocated_capital * pnl_pct
                    current_capital += pnl_brl
                    
                    trades.append({
                        "pnl_brl": round(pnl_brl, 2),
                        "entry_time": entry_time,
                        "exit_time": t_str,
                        "pnl_pct": round(pnl_pct * 100, 2),
                        "capital_after": round(current_capital, 2)
                    })
                    in_position = False
                    
        return trades
