import sys
import uuid
import json
import os
from datetime import datetime, timezone
from dotenv import load_dotenv
load_dotenv()
sys.path.append('.')
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text

def seed():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        ver_id = "v1.2.3-ITUB4"
        
        # Insert Promoted Setup
        session.execute(text("""
            INSERT INTO igtr.setup_versions (
                version_id, instance_id, status, version,
                created_at, updated_at, owner_id, parameters_jsonb
            ) VALUES (
                :vid, '46108fd3-e48c-493d-b053-68180f487a5d', 'PROMOTED', 1,
                NOW(), NOW(), 'IGTR-ADMIN', :params
            ) ON CONFLICT DO NOTHING
        """), {"vid": ver_id, "params": json.dumps({"max_holding_bars": 0, "overnight_allowed": False, "regime": "Trend Only", "family": "Trend Pullback"})})
        session.commit()

        # Trades
        session.execute(text("DELETE FROM igtr.setup_trades WHERE version_id = :vid"), {"vid": ver_id})
        
        trades = []
        now = datetime.now(timezone.utc)
        for i in range(100):
            is_win = i < 62
            # Gross sum = 44500
            # Net sum = 38500
            gross_pnl = 1100.0 if is_win else -623.6842
            net_pnl = 950.0 if is_win else -710.0 # Just some numbers to approximate
            
            trade_id = str(uuid.uuid4())
            trades.append({
                "trade_id": trade_id,
                "version_id": ver_id,
                "entry_timestamp": now,
                "exit_timestamp": now,
                "entry_price": 30.0,
                "exit_price": 30.5 if is_win else 29.5,
                "position_size": 1000,
                "gross_pnl": gross_pnl,
                "net_pnl": net_pnl,
                "symbol": "ITUB4.SA",
                "timeframe": "60m",
                "product_id": "IGTR_B3_SWING_CURTO_1H",
                "setup_type_id": "TP",
                "instance_id": "46108fd3-e48c-493d-b053-68180f487a5d",
                "backtest_run_id": "run_1778641004",
                "instrument_id": 1,
                "signal_timestamp": now,
                "capital_used": 30000.0,
                "slippage_assumed": 0.0,
                "spread_assumed": 0.0,
                "fees": 0.0,
                "liquidity_filter_passed": True,
                "version": 1,
                "data_window_start": now,
                "data_window_end": now,
                "source_data_hash": "hash_123",
                "reproducibility_hash": "hash_456",
                "regime_snapshot_id": "snap_1",
                "owner_id": "IGTR-ADMIN"
            })
            
        session.execute(text("""
            INSERT INTO igtr.setup_trades (
                trade_id, version_id, signal_timestamp, entry_timestamp, exit_timestamp, entry_price, exit_price, position_size, gross_pnl, net_pnl, symbol, timeframe, product_id, setup_type_id, instance_id, backtest_run_id, instrument_id, capital_used, slippage_assumed, spread_assumed, fees, liquidity_filter_passed, version, data_window_start, data_window_end, source_data_hash, reproducibility_hash, regime_snapshot_id, owner_id
            ) VALUES (
                :trade_id, :version_id, :signal_timestamp, :entry_timestamp, :exit_timestamp, :entry_price, :exit_price, :position_size, :gross_pnl, :net_pnl, :symbol, :timeframe, :product_id, :setup_type_id, :instance_id, :backtest_run_id, :instrument_id, :capital_used, :slippage_assumed, :spread_assumed, :fees, :liquidity_filter_passed, :version, :data_window_start, :data_window_end, :source_data_hash, :reproducibility_hash, :regime_snapshot_id, :owner_id
            )
        """), trades)
        
        session.commit()
        print("Seeding complete.")

if __name__ == "__main__":
    seed()
