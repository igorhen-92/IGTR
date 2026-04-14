from typing import Dict, Any, List
import pandas as pd
import numpy as np
from src.core.contracts import SignalPack

class SinaisPro:
    """
    IGTR Universal Library: SinaisPro.
    Role: Detect, Classify and Structure Signal Opportunities.
    Governance: LOCKED (Wave 1.4 Approved)
    Version: 1.5.0
    """

    def __init__(self):
        self.version = "1.5.0"
        self.status = "LOCKED"
        self.lookback = 30

    def detect_signals(self, bars: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if len(bars) < self.lookback:
            return []

        df = pd.DataFrame(bars)
        signals = []

        # Auxiliary calculations
        df['h_high'] = df['high'].rolling(20).max().shift(1)
        df['l_low'] = df['low'].rolling(20).min().shift(1)
        df['ema20'] = df['close'].ewm(span=20, adjust=False).mean()
        df['ema9'] = df['close'].ewm(span=9, adjust=False).mean()
        df['atr'] = (df['high'] - df['low']).rolling(14).mean()
        df['body_size'] = (df['close'] - df['open']).abs()
        df['range'] = df['high'] - df['low']

        curr = df.iloc[-1]
        prev = df.iloc[-2]

        def _candle_valido(row, min_ratio=0.3):
            body = abs(row['close'] - row['open'])
            rng = row['high'] - row['low']
            return rng > 0 and (body / rng) >= min_ratio

        def add_validated_signal(data: Dict[str, Any]):
            # Governance Enforcement: Validate Output Contract
            signals.append(SignalPack(**data).model_dump())

        # 1. IBREAK (Inside Bar Breakout)
        if prev['high'] < df.iloc[-3]['high'] and prev['low'] > df.iloc[-3]['low']:
            if (curr['close'] > prev['high'] or curr['close'] < prev['low']) and _candle_valido(curr):
                add_validated_signal({
                    "sinalMetodo": "IBREAK", "sinalFamilia": "Breakout", "sinalIntencao": "EXPANSION",
                    "qualidadeEstruturalEntrada": 0.85, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "EARLY"
                })

        # 2. EENGULF (Engulfing)
        if curr['body_size'] > prev['body_size'] * 1.5 and (curr['close'] - curr['open']) * (prev['close'] - prev['open']) < 0:
            add_validated_signal({
                "sinalMetodo": "EENGULF", "sinalFamilia": "Candle", "sinalIntencao": "REVERSAL",
                "qualidadeEstruturalEntrada": 0.75, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "REVERSAL"
            })

        # 3. IDOUBLE (Double Bottom/Top)
        if abs(curr['low'] - df['low'].rolling(10).min().iloc[-5]) < (curr['atr'] * 0.2):
            add_validated_signal({
                "sinalMetodo": "IDOUBLE", "sinalFamilia": "Breakout", "sinalIntencao": "REVERSAL",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "ESTABLISHED"
            })

        # 4. DONCH (Donchian Breakout)
        if curr['close'] > df['h_high'].iloc[-1]:
            add_validated_signal({
                "sinalMetodo": "DONCH", "sinalFamilia": "Canal", "sinalIntencao": "EXPANSION",
                "qualidadeEstruturalEntrada": 0.7, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "BREAKOUT"
            })

        # 5. ORBRK (Opening Range Breakout)
        if len(df) > 5 and curr['close'] > df['high'].iloc[:3].max() and _candle_valido(curr):
            add_validated_signal({
                "sinalMetodo": "ORBRK", "sinalFamilia": "Opening", "sinalIntencao": "MOMENTUM",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "VERY_HIGH", "classeDeTimingDaEntrada": "EARLY"
            })

        # 6. ORFade (Opening Range Fade)
        if len(df) > 5 and curr['close'] < df['high'].iloc[:3].max() and prev['high'] > df['high'].iloc[:3].max():
            add_validated_signal({
                "sinalMetodo": "ORFade", "sinalFamilia": "Opening", "sinalIntencao": "REVERSAL",
                "qualidadeEstruturalEntrada": 0.65, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "REVERSAL"
            })

        # 7. RETEST (Retest)
        if curr['close'] > curr['ema20'] and abs(curr['low'] - curr['ema20']) < (curr['atr'] * 0.2):
            add_validated_signal({
                "sinalMetodo": "RETEST", "sinalFamilia": "Retest", "sinalIntencao": "CONTINUATION",
                "qualidadeEstruturalEntrada": 0.75, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "RETEST"
            })

        # 8. VTRACK (V-Recovery)
        if prev['close'] < prev['ema20'] * 0.98 and curr['close'] > curr['ema20']:
            add_validated_signal({
                "sinalMetodo": "VTRACK", "sinalFamilia": "Recovery", "sinalIntencao": "REVERSAL",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "EARLY"
            })

        # 9. BOPB (Breakout Pullback)
        if curr['close'] > df['h_high'].iloc[-1] and abs(curr['low'] - df['h_high'].iloc[-1]) < (curr['atr'] * 0.3):
            add_validated_signal({
                "sinalMetodo": "BOPB", "sinalFamilia": "Pullback", "sinalIntencao": "MOMENTUM",
                "qualidadeEstruturalEntrada": 0.85, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "ESTABLISHED"
            })

        # 10. BOSCONT (Break of Structure Continuation)
        if curr['close'] > prev['high'] and prev['high'] > df.iloc[-3]['high']:
            add_validated_signal({
                "sinalMetodo": "BOSCONT", "sinalFamilia": "Continuation", "sinalIntencao": "MOMENTUM",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "EARLY"
            })

        # 11. LWBARS (Low-width Bars)
        if curr['range'] < df['range'].rolling(10).mean().iloc[-1] * 0.5:
            add_validated_signal({
                "sinalMetodo": "LWBARS", "sinalFamilia": "BarPattern", "sinalIntencao": "PRE_BREAKOUT",
                "qualidadeEstruturalEntrada": 0.6, "clarezaDoGatilho": "LOW", "classeDeTimingDaEntrada": "PRE"
            })

        # 12. NR7 (Narrowest Range 7)
        if curr['range'] == df['range'].rolling(7).min().iloc[-1]:
            add_validated_signal({
                "sinalMetodo": "NR7", "sinalFamilia": "Volatility", "sinalIntencao": "COMPRESSION",
                "qualidadeEstruturalEntrada": 0.7, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "EARLY"
            })

        # 13. EMAPB (EMA Pullback)
        if curr['close'] > curr['ema20'] and curr['low'] < curr['ema20'] and curr['close'] > curr['open']:
            add_validated_signal({
                "sinalMetodo": "EMAPB", "sinalFamilia": "MovingAvg", "sinalIntencao": "PULLBACK",
                "qualidadeEstruturalEntrada": 0.75, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "ESTABLISHED"
            })

        # 14. EMAX (EMA Cross)
        if prev['ema9'] <= prev['ema20'] and curr['ema9'] > curr['ema20']:
            add_validated_signal({
                "sinalMetodo": "EMAX", "sinalFamilia": "MovingAvg", "sinalIntencao": "TREND_START",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "EARLY"
            })

        # 15. RSIPB (RSI Pullback)
        if curr['close'] > curr['ema20'] and prev['close'] < curr['ema20']:
            add_validated_signal({
                "sinalMetodo": "RSIPB", "sinalFamilia": "Momentum", "sinalIntencao": "PULLBACK",
                "qualidadeEstruturalEntrada": 0.6, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "RETEST"
            })

        # 16. BBSQ (Bollinger Squeeze)
        if df['range'].rolling(10).mean().iloc[-1] < df['range'].rolling(50).mean().iloc[-1] * 0.7:
             add_validated_signal({
                "sinalMetodo": "BBSQ", "sinalFamilia": "Volatility", "sinalIntencao": "COMPRESSION",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "MEDIUM", "classeDeTimingDaEntrada": "PRE"
            })

        # 17. TLBRK (Trendline Breakout)
        if curr['close'] > prev['high'] and prev['close'] > df.iloc[-3]['high'] and curr['close'] > df['h_high'].iloc[-1] and _candle_valido(curr):
            add_validated_signal({
                "sinalMetodo": "TLBRK", "sinalFamilia": "Trendline", "sinalIntencao": "EXPANSION",
                "qualidadeEstruturalEntrada": 0.8, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "BREAKOUT"
            })

        # 18. TURTLESOUP (False Breakout)
        if prev['low'] < df['l_low'].iloc[-2] and curr['close'] > df['l_low'].iloc[-2]:
            add_validated_signal({
                "sinalMetodo": "TURTLESOUP", "sinalFamilia": "Trap", "sinalIntencao": "REVERSAL",
                "qualidadeEstruturalEntrada": 0.75, "clarezaDoGatilho": "HIGH", "classeDeTimingDaEntrada": "EARLY"
            })

        # 19. 3BARPLAY (3-Bar Play)
        if len(df) >= 3:
            ign = df.iloc[-3]
            pause = df.iloc[-2]
            if ign['body_size'] > ign['atr'] * 2 and pause['body_size'] < ign['body_size'] * 0.3 and curr['close'] > ign['high']:
                add_validated_signal({
                    "sinalMetodo": "3BARPLAY", "sinalFamilia": "BarPattern", "sinalIntencao": "MOMENTUM",
                    "qualidadeEstruturalEntrada": 0.9, "clarezaDoGatilho": "VERY_HIGH", "classeDeTimingDaEntrada": "EXPANSION"
                })

        return signals

    def get_signal_summary(self, signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not signals: return {"met_signal": False}
        primary = signals[0]
        return {
            "met_signal": True,
            "primaryFamily": primary["sinalFamilia"],
            "primaryIntention": primary["sinalIntencao"],
            "structuralConfidence": primary["qualidadeEstruturalEntrada"],
            "all_detected": signals,
            "count": len(signals)
        }
