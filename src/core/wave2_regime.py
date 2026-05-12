import logging
from typing import List, Dict
import statistics

logger = logging.getLogger(__name__)

class RegimeClassifier:
    """Classificador de Regimes de Mercado (Tendência e Volatilidade)"""

    @staticmethod
    def classify_period(closes: List[float], highs: List[float], lows: List[float]) -> Dict:
        """Classifica uma janela temporal baseado nos candles."""
        if not closes or len(closes) < 10:
            return {
                "regime_type": "UNKNOWN",
                "volatility_bucket": "UNKNOWN",
                "trend_strength": 0.0,
                "confidence": 0.0,
                "liquidity_score": 0.0
            }
            
        # 1. Calcular Trend Strength (Retorno da Janela)
        start_price = closes[0]
        end_price = closes[-1]
        trend_return = (end_price - start_price) / start_price if start_price > 0 else 0
        
        trend_strength = abs(trend_return)
        
        # 2. Calcular Volatilidade (Amplitude Média)
        amplitudes = [(h - l) / c for h, l, c in zip(highs, lows, closes) if c > 0]
        avg_vol = sum(amplitudes) / len(amplitudes) if amplitudes else 0
        
        # 3. Classificar Volatility Bucket
        if avg_vol > 0.015: # > 1.5% average candle amplitude
            vol_bucket = "HIGH_VOL"
        elif avg_vol < 0.005:
            vol_bucket = "LOW_VOL"
        else:
            vol_bucket = "NORMAL_VOL"
            
        # 4. Classificar Regime
        if trend_return > 0.05: # > 5% uptrend
            regime = "BULL"
        elif trend_return < -0.05: # < -5% downtrend
            regime = "BEAR"
        else:
            regime = "RANGE"
            
        # Se for range mas alta volatilidade, é um CHOP/WHIPSAW
        if regime == "RANGE" and vol_bucket == "HIGH_VOL":
            regime = "WHIPSAW"
            
        # 5. Confidence Score (Heurística simples)
        confidence = min(1.0, trend_strength * 10) if regime in ["BULL", "BEAR"] else min(1.0, avg_vol * 50)
        
        return {
            "regime_type": regime,
            "volatility_bucket": vol_bucket,
            "trend_strength": round(trend_strength, 4),
            "confidence": round(confidence, 2),
            "liquidity_score": 1.0 # Placeholder
        }
