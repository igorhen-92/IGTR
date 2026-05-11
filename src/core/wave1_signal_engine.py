import pandas as pd
import numpy as np

class Wave1SignalEngine:
    """
    Motor Vetorial Real. Calcula sinais de entrada/saída usando DataFrames.
    """
    
    @staticmethod
    def generate_sma_crossover_signals(df: pd.DataFrame, fast_period: int, slow_period: int) -> pd.DataFrame:
        """
        Recebe OHLCV. 
        Gera colunas: 'sma_fast', 'sma_slow', 'signal_long', 'signal_exit'.
        """
        df = df.copy()
        # Calcula Indicadores
        df['sma_fast'] = df['close'].rolling(window=fast_period).mean()
        df['sma_slow'] = df['close'].rolling(window=slow_period).mean()
        
        # Filtros de sinal cruzamento
        # Cruzou pra cima: fast > slow E (fast anterior <= slow anterior)
        df['cross_up'] = (df['sma_fast'] > df['sma_slow']) & (df['sma_fast'].shift(1) <= df['sma_slow'].shift(1))
        
        # Cruzou pra baixo: fast < slow E (fast anterior >= slow anterior)
        df['cross_down'] = (df['sma_fast'] < df['sma_slow']) & (df['sma_fast'].shift(1) >= df['sma_slow'].shift(1))
        
        # Sinais de Execução
        df['signal_long'] = df['cross_up']
        df['signal_exit'] = df['cross_down']
        
        return df
