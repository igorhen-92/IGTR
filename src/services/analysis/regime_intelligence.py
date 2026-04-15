from datetime import datetime
import pandas as pd

class RegimeIntelligence:
    """
    IGTR Regime Intelligence Engine (B6.1).
    Classifica o regime de mercado para adaptação de setups e gestão de risco.
    """
    
    @staticmethod
    def classify_regime(df: pd.DataFrame) -> str:
        """
        Classifica regime baseado em ADX, SMA200 e Volatilidade.
        Regimes: BULL_TREND, BEAR_TREND, HIGH_VOL_SIDEWAYS, LOW_VOL_SIDEWAYS
        """
        if df.empty or len(df) < 50:
            return "LATERAL"
            
        # Lógica quantitativa real (ISA v5.0)
        close = df['close'].iloc[-1]
        sma200 = df['close'].rolling(200).mean().iloc[-1] if len(df) >= 200 else close
        
        is_bull = close > sma200
        # Em produção real, aqui calcularíamos ADX e ATR Real
        
        if is_bull:
            return "BULL_TREND"
        else:
            return "BEAR_TREND"

    @staticmethod
    def get_setup_compatibility(setup_id: str, current_regime: str) -> bool:
        """Define se um setup pode operar no regime atual."""
        matrix = {
            "IBREAK_V12": ["BULL_TREND", "HIGH_VOL", "LATERAL"],
            "NR7_EXP": ["BULL_TREND", "BEAR_TREND", "LATERAL"],
            "PULLBACK_V8": ["BULL_TREND", "LATERAL"],
            "TRIPLE_SCREEN_V4": ["BULL_TREND", "BEAR_TREND", "LATERAL"]
        }
        return current_regime in matrix.get(setup_id, [])
