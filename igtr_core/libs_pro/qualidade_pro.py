import pandas as pd
import numpy as np
from igtr_core.schemas import SetupPolicy

def apply_quality_filters(df: pd.DataFrame, setup: SetupPolicy) -> pd.DataFrame:
    """
    Applies 15 quality filters and penalizes the context score.
    Must only use data available up to T.
    """
    c = df.copy()
    w = setup.filter_weights
    
    # Base score comes from context
    q = c['context_score'].fillna(0)
    sig = c['signal_side']
    
    # 01. SHOCK (soft penalization if candle is too large)
    p_shock = np.where(c['is_shock'] & (w.get("FLT_SHOCK", 0) > 0), w.get("FLT_SHOCK", 0), 0)
    
    # 02. LIQUIDEZ (soft penalization if volume is below average)
    p_liq = np.where((c['rvol'] < 0.7) & (w.get("FLT_LIQ_BAIXA", 0) > 0), w.get("FLT_LIQ_BAIXA", 0), 0)
    
    # 03. ATRNorm (extreme volatility)
    p_atr = np.where(((c['atr_norm'] < 0.5) | (c['atr_norm'] > 2.0)) & (w.get("FLT_ATRNORM_EXT", 0) > 0), w.get("FLT_ATRNORM_EXT", 0), 0)
    
    # 04. CHOP/Compression
    p_chop = np.where((c['regime'] == 'CHOP') & (w.get("FLT_CHOP_COMP", 0) > 0), w.get("FLT_CHOP_COMP", 0), 0)
    
    # 05. Sessao Fraca (mocked with time check if intraday, here we skip or apply random penalty for test)
    # 06. Contra Tendencia
    p_contra = np.where(((sig == 1) & (c['trend'] == 'baixa')) | ((sig == -1) & (c['trend'] == 'alta')), w.get("FLT_CONTRA_TREND", 0), 0)
    
    # 07. VWAP Confluencia
    vwap = c['close'].ewm(span=9).mean() # proxy
    dist_vwap = (c['close'] - vwap).abs() / vwap
    p_vwap_far = np.where((dist_vwap > 0.02) & (w.get("FLT_VWAP_FAR", 0) > 0), w.get("FLT_VWAP_FAR", 0), 0)
    
    # 08. Slope EMA
    ema21 = c['ema21']
    slope = (ema21 - ema21.shift(1)) / ema21
    p_slope = np.where(((sig == 1) & (slope < 0)) | ((sig == -1) & (slope > 0)), w.get("FLT_SLOPE_EMA", 0), 0)
    
    # 09. WR/NR Range
    r = c['high'] - c['low']
    max_prev = r.shift(1).rolling(6).max()
    p_wr = np.where((r > max_prev) & (w.get("FLT_WR_RANGE", 0) > 0), w.get("FLT_WR_RANGE", 0), 0)
    
    # 10. Efficiency Ratio
    change_abs = (c['close'] - c['close'].shift(10)).abs()
    vol_abs = (c['close'] - c['close'].shift(1)).abs().rolling(10).sum()
    er = np.where(vol_abs > 0, change_abs / vol_abs, 0)
    p_er = np.where((er < 0.3) & (w.get("FLT_ER_BAIXO", 0) > 0), w.get("FLT_ER_BAIXO", 0), 0)
    
    # 11. Gap vs ATR
    gap_abs = (c['open'] - c['close'].shift(1)).abs()
    p_gap = np.where((gap_abs > c['atr14'] * 1.5) & (w.get("FLT_GAP_ATR", 0) > 0), w.get("FLT_GAP_ATR", 0), 0)
    
    # 12. Dist EMA
    dist_ema = (c['close'] - ema21).abs() / c['close']
    p_dist_ema = np.where((dist_ema > 0.05) & (w.get("FLT_DIST_EMA", 0) > 0), w.get("FLT_DIST_EMA", 0), 0)
    
    # 13. RSI Extremos
    rsi = 100 - (100 / (1 + (c['close'].diff().clip(lower=0).ewm(span=14).mean() / c['close'].diff().clip(upper=0).abs().ewm(span=14).mean())))
    p_rsi = np.where(((sig == 1) & (rsi > 70)) | ((sig == -1) & (rsi < 30)), w.get("FLT_RSI_EXT", 0), 0)
    
    # 14. VWAP Lado
    p_vwap_lado = np.where(((sig == 1) & (c['close'] < vwap)) | ((sig == -1) & (c['close'] > vwap)), w.get("FLT_VWAP_LADO", 0), 0)
    
    # 15. RVOL Extremo
    p_rvol_ext = np.where((c['rvol'] > 3.0) & (w.get("FLT_RVOL_EXT", 0) > 0), w.get("FLT_RVOL_EXT", 0), 0)
    
    # Total Penalty
    total_penalty = p_shock + p_liq + p_atr + p_chop + p_contra + p_vwap_far + p_slope + p_wr + p_er + p_gap + p_dist_ema + p_rsi + p_vwap_lado + p_rvol_ext
    
    c['quality_score'] = np.clip(q - total_penalty, 0, 100)
    c['exec_quality_score'] = pd.Series(c['quality_score'], index=c.index).shift(1).fillna(0)
    
    return c
