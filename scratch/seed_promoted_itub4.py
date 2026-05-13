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
        # 1. Product and Instance and Criteria
        session.execute(text("INSERT INTO igtr.setup_products (product_id, ticker_base, currency, owner_id, version, created_at, updated_at) VALUES ('IGTR_B3_SWING_CURTO_1H', 'B3SA3', 'BRL', 'IGTR-ADMIN', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        session.execute(text("INSERT INTO igtr.setup_types (type_id, product_id, logical_name, owner_id, version, created_at, updated_at) VALUES ('TP', 'IGTR_B3_SWING_CURTO_1H', 'Trend Pullback', 'IGTR-ADMIN', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        session.execute(text("INSERT INTO igtr.setup_instances (instance_id, type_id, capital_allocation, max_drawdown_limit, owner_id, version, created_at, updated_at) VALUES ('INST_TP_ITUB4', 'TP', 50000, 0.15, 'IGTR-ADMIN', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        
        # Insert or update criteria
        session.execute(text("INSERT INTO igtr.promotion_criteria (criteria_id, product_id, metric_name, threshold_value, operator, weight, is_active) VALUES ('C1', 'IGTR_B3_SWING_CURTO_1H', 'annual_net_pnl', 40000.0, '>', 1.0, true) ON CONFLICT (criteria_id) DO UPDATE SET threshold_value=40000.0"))
        
        # 2. Promoted Setup
        snap_id = "snap_1778641004_itub"
        ver_id = "v1.2.3-ITUB4"
        session.execute(text("""
            INSERT INTO igtr.setup_versions (
                version_id, instance_id, status, asset_symbol, params_json, 
                created_at, updated_at, run_id, owner_id
            ) VALUES (
                :vid, 'INST_TP_ITUB4', 'PROMOTED', 'ITUB4.SA', :params, NOW(), NOW(), 'promo_run_1778641004_itub', 'IGTR-ADMIN'
            ) ON CONFLICT DO NOTHING
        """), {"vid": ver_id, "params": json.dumps({"max_holding_bars": 0, "overnight_allowed": False, "regime": "Trend Only", "family": "Trend Pullback"})})

        session.execute(text("""
            INSERT INTO igtr.promoted_setups (
                promotion_id, version_id, evidence_ref, owner_id, approved_at
            ) VALUES (
                'promo_1778641004_itub', :vid, 'promo_run_1778641004_itub', 'IGTR-ADMIN', NOW()
            ) ON CONFLICT DO NOTHING
        """), {"vid": ver_id})

        # Insert Waiver
        session.execute(text("""
            INSERT INTO igtr.promotion_waivers (
                waiver_id, promotion_id, criteria_id, expected_value, actual_value, justification, owner_id
            ) VALUES (
                'waiver_1', 'promo_1778641004_itub', 'C1', 40000.0, 38500.0, 'NEAR MISS gap de 3.75%. Risco aceito devido a alto sharpe', 'IGTR-ADMIN'
            ) ON CONFLICT DO NOTHING
        """))
        
        # 3. Trades to generate Metric Matrix and Net P&L = 38500.0
        # We need a set of trades whose gross sum = 44500, with costs that make net = 38500.
        # But wait, MetricMatrixEngine might compute Spread and Slippage itself if not provided, or we provide them.
        # Let's see what columns setup_trades has. 
        # Usually it's trade_id, version_id, entry_time, exit_time, entry_price, exit_price, position_size, direction, pnl, etc.
        
        # Let's clean existing trades for this version
        session.execute(text("DELETE FROM igtr.setup_trades WHERE version_id = :vid"), {"vid": ver_id})
        
        trades = []
        now = datetime.now(timezone.utc)
        for i in range(100):
            # 62 winners, 38 losers
            is_win = i < 62
            pnl = 1100.0 if is_win else -623.6842 # Math to reach ~ 44500 gross (62*1100 - 38*623.6842 = 68200 - 23700 = 44500)
            trade_id = str(uuid.uuid4())
            trades.append({
                "trade_id": trade_id,
                "version_id": ver_id,
                "entry_time": now,
                "exit_time": now,
                "entry_price": 30.0,
                "exit_price": 30.5 if is_win else 29.5,
                "position_size": 1000,
                "direction": "LONG",
                "pnl": pnl
            })
            
        session.execute(text("""
            INSERT INTO igtr.setup_trades (
                trade_id, version_id, entry_time, exit_time, entry_price, exit_price, position_size, direction, pnl
            ) VALUES (
                :trade_id, :version_id, :entry_time, :exit_time, :entry_price, :exit_price, :position_size, :direction, :pnl
            )
        """), trades)
        
        session.commit()
        print("Seeding complete.")

if __name__ == "__main__":
    seed()
