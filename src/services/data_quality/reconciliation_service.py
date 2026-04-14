from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd

from src.models.market_data import MarketBar
from src.utils.logger import base_logger as logger

class DataQualityReconciler:
    """
    Sovereign Data Quality & Reconciliation Engine (Rule 9, 10).
    Checks structural integrity and assigns confidence scores per bar.
    """

    @staticmethod
    def validate_bar_integrity(bar: MarketBar) -> bool:
        """
        Rule 10: Strict Structural OHLC Integrity Check.
        """
        try:
            # 1. Price Logic: High must be the absolute peak
            if bar.high < bar.low or bar.high < bar.open or bar.high < bar.close:
                logger.error(f"[Quality] Integrity Violation: High {bar.high} for {bar.instrument_id}")
                return False

            # 2. Price Logic: Low must be the absolute floor
            if bar.low > bar.open or bar.low > bar.close:
                logger.error(f"[Quality] Integrity Violation: Low {bar.low} for {bar.instrument_id}")
                return False

            # 3. Volume Sanity (Rule 10)
            if bar.volume < 0:
                logger.error(f"[Quality] Integrity Violation: Negative Volume {bar.volume}")
                return False
                
            # Possible outlier check: volume should be > 0 for STOCKS (mostly)
            if bar.volume == 0:
                logger.warning(f"[Quality] Potential Gap: Zero Volume for {bar.instrument_id}")

            # 4. Freshness check (Rule 10): Ensure bar is not in the future
            now = datetime.now()
            if bar.time > now:
                logger.warning(f"[Quality] Freshness Violation: Future bar {bar.time}")
                return False

            return True
        except Exception as e:
            logger.error(f"[Quality] Error during structural validation: {e}")
            return False

    @staticmethod
    def validate_series_consistency(bars: List[MarketBar], max_gap_hours: int = 4) -> bool:
        """
        Rule 10: Timestamp ordering, Duplicity, and Gaps.
        """
        if not bars:
            return True
            
        last_time = None
        seen_timestamps = set()
        
        for bar in bars:
            # 1. Duplication (Rule 10)
            if bar.time in seen_timestamps:
                logger.error(f"[Quality] Duplicity Violation: {bar.time} for {bar.instrument_id}")
                return False
            seen_timestamps.add(bar.time)
            
            # 2. Ordering (Rule 10)
            if last_time:
                if bar.time <= last_time:
                    logger.error(f"[Quality] Ordering Violation: {bar.time} <= {last_time}")
                    return False
                
                # 3. Gap Analysis (Rule 10)
                # Note: This is simplified for hourly/daily windows. 
                # Real logic should check against Market Calendar.
                gap = (bar.time - last_time).total_seconds() / 3600
                if gap > max_gap_hours:
                    # Log gap but don't strictly fail yet unless specified (degraded state Rule 11)
                    logger.warning(f"[Quality] Large Gap Detected: {gap:.1f} hours at {bar.time}")

            last_time = bar.time
            
        return True

    @staticmethod
    def assign_confidence_score(bar: MarketBar) -> float:
        """
        Rule 9: Assigns a confidence score (0.0 to 1.0).
        - 1.0: Real data from primary provider.
        - 0.5: Fallback timeframe (e.g. 1d instead of requested 1h).
        - 0.0: Suspect data.
        """
        # Logic: If source contains fallback metadata (to be implemented in providers)
        # For now, base it on provider ID and structural validity.
        score = 1.0
        
        # Simple rule: If volume is 0 for a stock, decrease confidence (potential gap)
        if bar.volume == 0:
            score -= 0.3
            
        return max(0.0, score)

    @staticmethod
    def reconcile_divergence(
        bars_a: List[MarketBar], 
        bars_b: List[MarketBar], 
        threshold_pct: float = 0.005
    ) -> List[MarketBar]:
        """
        Rule 9: Reconcile conflicts between sources (Source A is Primary).
        Threshold represents max allowed divergence (e.g. 0.5%).
        """
        if not bars_b:
            return bars_a
        if not bars_a:
            return bars_b
            
        # Create map for O(1) comparison
        map_b = {b.time: b for b in bars_b}
        reconciled = []
        
        for p in bars_a:
            if p.time in map_b:
                s = map_b[p.time]
                diff = abs(p.close - s.close) / p.close
                
                if diff > threshold_pct:
                    logger.warning(f"[Quality] Divergence detected at {p.time}: {diff*100:.2f}%")
                    # Rule 9: If divergence exceeds threshold, log and flag.
                    # We keep Primary (A) but could use confidence to choose.
                
            reconciled.append(p)
            
        return reconciled
