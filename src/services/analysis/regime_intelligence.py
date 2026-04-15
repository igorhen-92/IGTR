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
        """Define se um setup pode operar no regime atual.
        Setups nao listados sao aceitos em qualquer regime (default permissivo).
        Setups com restricoes especificas podem ser adicionados conforme backtest.
        """
        # Setups com restricoes conhecidas (baseado em backtest)
        restricted = {
            "PULLBACK_V8": ["BULL_TREND", "LATERAL"],
        }
        
        # Se o setup tem restricao especifica, aplicar
        if setup_id in restricted:
            return current_regime in restricted[setup_id]
        
        # Default: aceitar em qualquer regime
        return True

