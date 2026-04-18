from typing import Dict, Any, List, Optional
import pandas as pd
import numpy as np
from src.core.contracts_v2 import ContextoProOutput, SystemMetadata

class ContextoProV2:
    """
    ContextoPro v2.0 - Inteligência de Regime e Filtragem Dinâmica.
    Superior a corretoras: Análise multidimensional (Tendência, Vol, Liq, Estrutura).
    """
    
    def __init__(self, metadata: SystemMetadata, df: pd.DataFrame):
        self.metadata = metadata
        self.df = df.copy()
        self._prepare_indicators()

    def _prepare_indicators(self):
        close = self.df['close']
        high = self.df['high']
        low = self.df['low']
        volume = self.df.get('volume', pd.Series(1, index=self.df.index))
        
        # EMAs
        self.df['ema_9'] = close.ewm(span=9, adjust=False).mean()
        self.df['ema_21'] = close.ewm(span=21, adjust=False).mean()
        self.df['ema_50'] = close.ewm(span=50, adjust=False).mean()
        
        # RSI
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        self.df['rsi_14'] = 100 - (100 / (1 + rs))
        
        # ATR & Volatilidade
        tr = pd.concat([high - low, 
                        (high - close.shift()).abs(), 
                        (low - close.shift()).abs()], axis=1).max(axis=1)
        self.df['atr_14'] = tr.rolling(14).mean()
        self.df['atr_50'] = tr.rolling(50).mean()
        self.df['atr_norm'] = self.df['atr_14'] / self.df['atr_50']
        
        # ADX (Simplificado)
        up_move = (high - high.shift()).clip(lower=0)
        down_move = (low.shift() - low).clip(lower=0)
        plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
        minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
        self.df['plus_di'] = 100 * (pd.Series(plus_dm, index=self.df.index).rolling(14).mean() / self.df['atr_14'])
        self.df['minus_di'] = 100 * (pd.Series(minus_dm, index=self.df.index).rolling(14).mean() / self.df['atr_14'])
        dx = 100 * (abs(self.df['plus_di'] - self.df['minus_di']) / (self.df['plus_di'] + self.df['minus_di']))
        self.df['adx_14'] = dx.rolling(14).mean()
        
        # Volume/Liquidez
        self.df['vol_ema_50'] = volume.ewm(span=50, adjust=False).mean()
        self.df['rvol'] = volume / self.df['vol_ema_50']
        
        # Compression
        self.df['stdev_10'] = close.rolling(10).std()
        self.df['stdev_30'] = close.rolling(30).std()
        self.df['compression'] = self.df['stdev_10'] < (self.df['stdev_30'] * 0.6)

    def execute(self, idx: int) -> Dict[str, Any]:
        curr = self.df.iloc[idx]
        prev = self.df.iloc[idx-1]
        
        # 1. Tendências
        tp = "UPTREND" if curr['ema_9'] > curr['ema_21'] and curr['ema_21'] > curr['ema_50'] else \
             "DOWNTREND" if curr['ema_9'] < curr['ema_21'] and curr['ema_21'] < curr['ema_50'] else "SIDEWAYS"
             
        slope5 = (curr['close'] - self.df.iloc[idx-5]['close']) / self.df.iloc[idx-5]['close']
        micro = "UP" if slope5 > 0 else "DOWN" if slope5 < 0 else "FLAT"
        
        # 2. Shocks
        range_hl = curr['high'] - curr['low']
        gap_abs = abs(curr['open'] - prev['close'])
        choque_vol = range_hl > (curr['atr_14'] * 1.8)
        choque_gap = gap_abs > (curr['atr_14'] * 1.5)
        choque_volume = curr['rvol'] > 2.5
        shock_flag = choque_vol or choque_gap or choque_volume
        
        # 3. Regime ID
        regime = "SHOCK" if shock_flag else \
                 "EXIT" if (curr['atr_norm'] > 2.2 or curr['rsi_14'] > 85 or curr['rsi_14'] < 15) else \
                 "CHOP" if (curr['compression'] or curr['adx_14'] < 18) else \
                 "TREND" if (curr['adx_14'] > 22 and tp != "SIDEWAYS") else "NEUTRAL"
                 
        # 4. Context Score (0-100)
        score = 50.0
        if regime == "TREND":
            score += 20.0
            if tp.startswith("UP") and micro == "UP": score += 10.0
        
        if curr['atr_norm'] > 1.3: score -= 15.0
        elif curr['atr_norm'] < 0.9: score += 10.0
        
        output = {
            "metadata": self.metadata,
            "trendState": tp,
            "volatilityState": "HIGH" if curr['atr_norm'] > 1.3 else "LOW" if curr['atr_norm'] < 0.7 else "NORMAL",
            "liquidityState": "HIGH" if curr['rvol'] > 1.5 else "LOW" if curr['rvol'] < 0.6 else "NORMAL",
            "momentumState": "STRONG" if score > 70 else "WEAK" if score < 40 else "NORMAL",
            "structureState": "COMPRESSED" if curr['compression'] else "EXPANDED",
            "localRegime": regime,
            "higherRegime": "STABLE", # Placeholder
            "macroRegime": "BULL" if tp == "UPTREND" else "BEAR",
            "mtfAlignment": 1.0 if tp == "UPTREND" else 0.5,
            "fragilityState": "FRAGILE" if shock_flag else "STABLE",
            "continuationState": "YES" if regime == "TREND" else "NO",
            "runnerPotential": 0.8 if regime == "TREND" and score > 70 else 0.3,
            "executionDifficulty": 0.7 if curr['atr_norm'] > 1.3 else 0.2,
            "tradeContextClass": regime
        }
        
        return ContextoProOutput(**output).model_dump()
