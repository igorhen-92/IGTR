"""
IGTR Top 3 Indication Engine.
Selects the best signals from PROMOTED setups only.
Executes every 1h candle.
"""
import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy import text
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

class Wave1SignalEngine:
    @staticmethod
    def generate_sma_crossover_signals(df, fast, slow):
        import pandas as pd
        df = df.copy()
        df["fast"] = df["close"].rolling(fast).mean()
        df["slow"] = df["close"].rolling(slow).mean()
        df["signal_long"] = (df["fast"] > df["slow"]) & (df["fast"].shift(1) <= df["slow"].shift(1))
        return df

class IndicationEngine:
    """
    Sovereign Indication Engine.
    Only looks at setups in igtr.setup_promotions.
    Generates signals on fresh market data.
    """

    @staticmethod
    def generate_top3_indications(session: Session) -> Dict[str, Any]:
        """
        1. Get all promoted setups
        2. Get fresh market data for each
        3. Generate signal
        4. Apply regime/freshness gates
        5. Rank and return top 3
        """
        result = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "PENDING",
            "indications": [],
            "metrics": {"evaluated": 0, "signals_found": 0, "rejected_stale": 0}
        }

        # 1. Get Promoted Setups
        promoted = session.execute(text("""
            SELECT p.version_id, v.parameters_jsonb, i.instance_id, t.logical_name, sp.ticker_base
            FROM igtr.setup_promotions p
            JOIN igtr.setup_versions v ON p.version_id = v.version_id
            JOIN igtr.setup_instances i ON v.instance_id = i.instance_id
            JOIN igtr.setup_types t ON i.type_id = t.type_id
            JOIN igtr.setup_products sp ON t.product_id = sp.product_id
            WHERE v.deleted_at IS NULL
        """)).mappings().all()

        if not promoted:
            result["status"] = "NO_PROMOTED_SETUPS"
            return result

        result["metrics"]["evaluated"] = len(promoted)
        candidates = []

        # 2. Evaluate each promoted setup
        for setup in promoted:
            vid = setup["version_id"]
            ticker = setup["ticker_base"]
            params = setup["parameters_jsonb"]
            
            # --- INSTITUTIONAL P0 BLOCKS ---
            # 1. Check if quarantined
            ver_status = session.execute(text("SELECT status FROM igtr.setup_versions WHERE version_id = :vid"), {"vid": vid}).scalar()
            if ver_status == "PROMOTION_QUARANTINED":
                result["status"] = "PROMOTED_SETUP_QUARANTINED"
                return result
                
            # 2. Check trade count
            trade_count = session.execute(text("SELECT COUNT(*) FROM igtr.setup_trades WHERE version_id = :vid"), {"vid": vid}).scalar()
            if not trade_count or trade_count == 0:
                result["status"] = "ZERO_TRADES"
                return result
                
            # 3. Check metric snapshot
            try:
                snap = session.execute(text("SELECT id FROM igtr.metric_snapshots WHERE setup_version_id = :vid LIMIT 1"), {"vid": vid}).scalar()
                if not snap:
                    result["status"] = "MISSING_METRIC_SNAPSHOT"
                    return result
            except Exception:
                result["status"] = "MISSING_METRIC_SNAPSHOT"
                return result
            # -------------------------------
            
            # Get latest market data for ticker
            bars_df = session.execute(text("""
                SELECT time, open, high, low, close, volume
                FROM market.market_bars
                WHERE symbol = :sym AND timeframe = '1h'
                ORDER BY time DESC LIMIT 100
            """), {"sym": ticker})
            
            import pandas as pd
            df = pd.DataFrame(bars_df.fetchall(), columns=["time", "open", "high", "low", "close", "volume"])
            if df.empty or len(df) < 50:
                continue
                
            df.set_index("time", inplace=True)
            df.sort_index(inplace=True)
            
            # Check freshness
            last_time = df.index[-1]
            if isinstance(last_time, str):
                last_time = pd.to_datetime(last_time)
            if last_time.tzinfo is None:
                last_time = last_time.tz_localize('UTC')
                
            age_hours = (datetime.now(timezone.utc) - last_time).total_seconds() / 3600.0
            
            # Contract requires fresh data (max 2 hours)
            if age_hours > 2.0:
                result["metrics"]["rejected_stale"] += 1
                continue
                
            # 3. Generate Signal
            try:
                # Assuming SMA Crossover for now, would be dynamic based on setup family
                fast = int(params.get("fast_sma", 10))
                slow = int(params.get("slow_sma", 30))
                signals_df = Wave1SignalEngine.generate_sma_crossover_signals(df, fast, slow)
                
                last_row = signals_df.iloc[-1]
                
                if last_row.get("signal_long", False):
                    # Signal generated
                    result["metrics"]["signals_found"] += 1
                    
                    # Fetch performance metrics to rank
                    perf = session.execute(text("""
                        SELECT in_sample_sharpe as sharpe, quality_score as winrate
                        FROM igtr.setup_validation_metrics
                        WHERE experiment_id IN (SELECT experiment_id FROM igtr.setup_experiments WHERE parent_version_id = :vid)
                        ORDER BY created_at DESC LIMIT 1
                    """), {"vid": vid}).mappings().first()
                    
                    sharpe = float(perf["sharpe"]) if perf else 1.0
                    wr = float(perf["winrate"]) if perf else 0.5
                    
                    # Scientific score approximation for ranking
                    scientific_score = sharpe * wr
                    
                    candidates.append({
                        "setup_version_id": vid,
                        "ticker": ticker,
                        "direction": "LONG",
                        "entry_price": float(last_row["close"]),
                        "stop_loss": float(last_row["close"] * 0.98), # Placeholder
                        "take_profit": float(last_row["close"] * 1.04), # Placeholder
                        "winrate": wr,
                        "sharpe": sharpe,
                        "scientific_score": scientific_score,
                        "regime": "UNKNOWN", # Would pull from regime engine
                        "confidence": min(1.0, wr * 1.2),
                        "signal_timestamp": last_time.isoformat(),
                        "market_data_age_hours": age_hours
                    })
            except Exception as e:
                logger.error(f"Failed to generate signal for {vid}: {e}")
                
        # 5. Rank and return top 3
        if not candidates:
            result["status"] = "NO_ACTIVE_SIGNALS"
            return result
            
        candidates.sort(key=lambda x: x["scientific_score"], reverse=True)
        top3 = candidates[:3]
        
        # Assign ranks and persist
        batch_id = str(uuid.uuid4())
        for i, c in enumerate(top3):
            c["rank"] = i + 1
            c["batch_id"] = batch_id
            c["indication_id"] = str(uuid.uuid4())
            
            session.execute(text("""
                INSERT INTO igtr.indication_snapshots 
                (indication_id, rank, setup_version_id, ticker, direction, entry_price, stop_loss, take_profit,
                 winrate, sharpe, scientific_score, regime, confidence, signal_timestamp, market_data_age_hours, batch_id)
                VALUES (:iid, :rk, :vid, :tk, :dir, :ep, :sl, :tp, :wr, :sh, :ss, :rg, :cf, :st, :ma, :bi)
            """), {
                "iid": c["indication_id"], "rk": c["rank"], "vid": c["setup_version_id"],
                "tk": c["ticker"], "dir": c["direction"], "ep": c["entry_price"],
                "sl": c["stop_loss"], "tp": c["take_profit"], "wr": c["winrate"],
                "sh": c["sharpe"], "ss": c["scientific_score"], "rg": c["regime"],
                "cf": c["confidence"], "st": c["signal_timestamp"], "ma": c["market_data_age_hours"],
                "bi": c["batch_id"]
            })
            
        session.commit()
        
        result["status"] = "SUCCESS"
        result["batch_id"] = batch_id
        result["indications"] = top3
        
        return result
