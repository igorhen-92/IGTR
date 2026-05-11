import pandas as pd
import numpy as np
from datetime import datetime
from src.models.wave1 import SetupTrade
import uuid

class Wave1BacktestEngine:
    """
    Backtester Vetorial rápido. Consome Sinais, processa com slippage, 
    e gera Trade List Real como objetos SQLAlchemy.
    """
    
    @staticmethod
    def execute_vectorized_backtest(df: pd.DataFrame, slippage_pct: float = 0.001) -> list[dict]:
        """
        Recebe DF com Sinais (signal_long, signal_exit) e Preços (open, close, high, low).
        Retorna lista de trades para bulk insert.
        """
        trades = []
        in_position = False
        entry_price = 0.0
        entry_time = None
        signal_time = None
        max_favorable = 0.0
        max_adverse = 0.0
        
        for index, row in df.iterrows():
            if in_position:
                # Update MFE / MAE
                current_high = row['high']
                current_low = row['low']
                
                # Para posição LONG:
                mfe_potential = (current_high - entry_price) / entry_price
                mae_potential = (current_low - entry_price) / entry_price
                
                if mfe_potential > max_favorable:
                    max_favorable = mfe_potential
                if mae_potential < max_adverse:
                    max_adverse = mae_potential
                
                # Check Exit
                if row['signal_exit']:
                    # Exit no fechamento da barra para simplificar no piloto (P3)
                    raw_exit = row['close']
                    exit_price = raw_exit * (1 - slippage_pct) # Paga slippage na saida
                    
                    gross_pnl = (exit_price - entry_price)
                    pnl_r = gross_pnl / entry_price
                    
                    trades.append({
                        "signal_timestamp": signal_time,
                        "entry_timestamp": entry_time,
                        "entry_price": entry_price,
                        "exit_timestamp": index,
                        "exit_price": exit_price,
                        "exit_reason": "SIGNAL",
                        "position_size": 1.0, # Lote fixo 1
                        "capital_used": entry_price,
                        "gross_pnl": gross_pnl,
                        "net_pnl": gross_pnl, # Assumindo fees = 0 aqui, incorporados no slippage
                        "pnl_r": pnl_r,
                        "mfe": max_favorable,
                        "mae": max_adverse,
                        "holding_period": 0, # Placeholder
                        "slippage_assumed": slippage_pct
                    })
                    in_position = False
                    
            else:
                # Check Entry
                if row['signal_long']:
                    signal_time = index
                    # Simula entrada na PRÓXIMA abertura (Day Trade / Swing Trade realístico)
                    # Para simplificar aqui no loop (sem lookahead), entramos no close ou open atual.
                    # Correto: Usar `close` atual como proxy de entrada em delay zero, ou deslocar a série.
                    # Usaremos o `close` com slippage punitivo.
                    raw_entry = row['close']
                    entry_price = raw_entry * (1 + slippage_pct) # Paga slippage na entrada
                    entry_time = index
                    in_position = True
                    max_favorable = 0.0
                    max_adverse = 0.0
                    
        return trades
