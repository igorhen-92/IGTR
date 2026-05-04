import pandas as pd
import numpy as np

def calculate_adx(high: pd.Series, low: pd.Series, close: pd.Series, length: int = 14) -> pd.Series:
    up = high - high.shift(1)
    down = low.shift(1) - low
    
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)
    
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    # EWM for RMA equivalent in pandas
    atr = tr.ewm(alpha=1/length, adjust=False).mean()
    plus_di = 100 * pd.Series(plus_dm, index=high.index).ewm(alpha=1/length, adjust=False).mean() / atr
    minus_di = 100 * pd.Series(minus_dm, index=low.index).ewm(alpha=1/length, adjust=False).mean() / atr
    
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    adx = dx.ewm(alpha=1/length, adjust=False).mean()
    
    return adx.fillna(0)

def calculate_context(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates context indicators using vectorized operations.
    Must ONLY use data available at row 'i' to compute context for row 'i'.
    """
    c = df.copy()
    
    # EMAs
    c['ema9'] = c['close'].ewm(span=9, adjust=False).mean()
    c['ema21'] = c['close'].ewm(span=21, adjust=False).mean()
    c['ema50'] = c['close'].ewm(span=50, adjust=False).mean()
    
    # Trend
    conditions = [
        (c['ema9'] > c['ema21']) & (c['ema21'] > c['ema50']),
        (c['ema9'] < c['ema21']) & (c['ema21'] < c['ema50'])
    ]
    choices = ['alta', 'baixa']
    c['trend'] = np.select(conditions, choices, default='lateral')
    
    # Volatility / ATR Norm
    c['atr14'] = (c['high'] - c['low']).ewm(alpha=1/14, adjust=False).mean()
    c['atr50'] = (c['high'] - c['low']).ewm(alpha=1/50, adjust=False).mean()
    c['atr_norm'] = np.where(c['atr50'] > 0, c['atr14'] / c['atr50'], 1.0)
    
    # ADX
    c['adx'] = calculate_adx(c['high'], c['low'], c['close'], 14)
    
    # RVOL (Relative Volume)
    c['vol_sma20'] = c['volume'].rolling(20).mean()
    c['rvol'] = np.where(c['vol_sma20'] > 0, c['volume'] / c['vol_sma20'], 1.0)
    
    # Regime Classification (Simplified based on Pine)
    # Note: SHOCK could be defined by a very large candle.
    c['candle_size'] = (c['close'] - c['open']).abs()
    c['is_shock'] = c['candle_size'] > (c['atr14'] * 2.5)
    
    def determine_regime(row):
        if row['is_shock']: return 'SHOCK'
        if row['atr_norm'] > 1.3: return 'HIGHVOL'
        if row['atr_norm'] < 0.7: return 'LOWVOL'
        if row['trend'] == 'lateral' and row['adx'] < 15: return 'CHOP'
        if row['trend'] == 'lateral': return 'RANGE'
        return 'TREND'
        
    c['regime'] = c.apply(determine_regime, axis=1)
    
    # Context Score (0-100)
    # Higher ADX and clearer trend = better context score
    score = np.where(c['trend'] != 'lateral', 50 + c['adx'], 30 + c['adx'])
    c['context_score'] = np.clip(score, 0, 100)
    
    return c
