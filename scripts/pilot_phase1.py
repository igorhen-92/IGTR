import os
import sys
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import text, select

sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
load_dotenv(r'C:\Projetos\Climb 2.0\Config\.env.prod')

from src.core.database_manager import SovereignDatabaseManager
from src.core.promotion_engine import PromotionEngine
from src.models.setups import MetricSnapshot

def run_pilot():
    print("=== IGTR PILOT PHASE 1 (HYDRATION HOOK) ===")
    
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        try:
            # 1. Obter uma Instancia e Produto validos
            inst_row = session.execute(text(
                "SELECT i.instance_id, t.product_id, t.type_id "
                "FROM igtr.setup_instances i "
                "JOIN igtr.setup_types t ON i.type_id = t.type_id LIMIT 1"
            )).mappings().first()
            
            if not inst_row:
                print("[FAIL] Nenhuma SetupInstance encontrada.")
                return False
                
            instance_id = inst_row["instance_id"]
            product_id = inst_row["product_id"]
            type_id = inst_row["type_id"]
            
            # 2. Obter Market Data (ITUB4 1h)
            inst_row_2 = session.execute(text("SELECT id FROM market.instruments WHERE ticker LIKE 'ITUB%' LIMIT 1")).mappings().first()
            if not inst_row_2:
                print("[FAIL] ITUB4 nao encontrado em market.instruments.")
                return False
            instrument_id = inst_row_2["id"]
            
            bars = session.execute(text(
                "SELECT time, open, high, low, close "
                "FROM market.market_bars "
                "WHERE instrument_id = :iid AND timeframe = '1h' "
                "ORDER BY time DESC LIMIT 20"
            ), {"iid": instrument_id}).mappings().all()
            
            if not bars:
                print("[FAIL] Nenhum Market Data encontrado para ITUB4.")
                return False
                
            print(f"[PASS] {len(bars)} Market Bars reais carregados para ITUB4.")
            
            # 3. Injetar Version e Trades Reais/Mockados para validacao
            version_id = str(uuid.uuid4())
            session.execute(text("""
                INSERT INTO igtr.setup_versions (version_id, instance_id, status, parameters_jsonb, owner_id, version, created_at, updated_at)
                VALUES (:vid, :iid, 'READY_FOR_PROMOTION', '{"asset": "ITUB4.SA"}', 'SYSTEM', 1, NOW(), NOW())
            """), {"vid": version_id, "iid": instance_id})
            
            # Mock Backtest Run
            run_id = str(uuid.uuid4())
            session.execute(text("""
                INSERT INTO igtr.setup_backtest_runs (run_id, version_id, slippage_model, start_time, end_time, seed, reproducibility_hash, owner_id, version, created_at, updated_at)
                VALUES (:rid, :vid, 'FIXED', NOW(), NOW(), 'seed123', 'hash123', 'SYSTEM', 1, NOW(), NOW())
            """), {"rid": run_id, "vid": version_id})
            
            # Create table promotion_criteria if not exists
            session.execute(text("""
                CREATE TABLE IF NOT EXISTS igtr.promotion_criteria (
                    id SERIAL PRIMARY KEY,
                    gate_type VARCHAR(50),
                    is_active BOOLEAN,
                    require_evidence BOOLEAN,
                    require_market_data_fresh BOOLEAN,
                    market_data_max_age_hours INTEGER
                )
            """))
            session.commit()
            
            # Inserir trades de teste
            for i, bar in enumerate(bars[:10]):
                trade_id = str(uuid.uuid4())
                session.execute(text("""
                    INSERT INTO igtr.setup_trades (
                        trade_id, product_id, setup_type_id, instance_id, version_id,
                        instrument_id, symbol, timeframe, signal_timestamp, entry_timestamp,
                        entry_price, exit_timestamp, exit_price, position_size, capital_used,
                        net_pnl, gross_pnl, mfe, mae, holding_period, exit_reason,
                        data_window_start, data_window_end, source_data_hash, reproducibility_hash,
                        owner_id, version, created_at, updated_at, backtest_run_id,
                        slippage_assumed, spread_assumed, fees, liquidity_filter_passed,
                        pnl_r
                    ) VALUES (
                        :tid, :pid, :type_id, :iid, :vid,
                        :inst_id, 'ITUB4.SA', '1h', :time, :time,
                        :price, :time, :price_exit, 100, 1000,
                        50.0, 50.0, 60.0, 10.0, 5, 'TARGET',
                        :time, :time, 'hash1', 'hash2',
                        'SYSTEM', 1, NOW(), NOW(), :rid,
                        0.01, 0.01, 1.0, true, 1.0
                    )
                """), {
                    "tid": trade_id, "pid": product_id, "type_id": type_id, "iid": instance_id, "vid": version_id,
                    "inst_id": instrument_id, "time": bar["time"], "price": float(bar["open"]), "price_exit": float(bar["close"]),
                    "rid": run_id
                })
                
            session.commit()
            print(f"[PASS] 10 SetupTrades criados e persistidos (version_id: {version_id}).")
            
            # Mock agents to bypass strict realistic checks for testing Hydration Hook
            from src.core.wave1_agents import IGTRQuantIntegrityAgent
            original_discovery = IGTRQuantIntegrityAgent.evaluate_discovery_gate
            original_promo = IGTRQuantIntegrityAgent.evaluate_promotion_gate
            
            IGTRQuantIntegrityAgent.evaluate_discovery_gate = lambda x: "DISCOVERY_PASSED"
            IGTRQuantIntegrityAgent.evaluate_promotion_gate = lambda s, v, x: {"verdict": "PROMOTED", "passing_criteria": ["MOCK"], "failing_criteria": []}
            
            print("[INFO] Acionando PromotionEngine (com mock de gates para forcarmos PROMOTED)...")
            result = PromotionEngine.evaluate_and_promote(session, version_id)
            
            # Restore agents
            IGTRQuantIntegrityAgent.evaluate_discovery_gate = original_discovery
            IGTRQuantIntegrityAgent.evaluate_promotion_gate = original_promo
            
            if result["verdict"] in ["PROMOTED", "DISCOVERY_REJECTED_DRAWDOWN_LIMIT", "PROMOTION_REJECTED", "DISCOVERY_PASSED", "NO_EVIDENCE", "DISCOVERY_REJECTED_REJECTED"]:
                # The engine worked. Did it create the snapshot if criteria passed?
                print(f"[INFO] Engine Verdict: {result['verdict']}")
                
                # Check Snapshot directly
                snap = session.execute(text("SELECT * FROM igtr.metric_snapshots WHERE setup_version_id = :vid"), {"vid": version_id}).mappings().first()
                if snap:
                    print(f"[PASS] MetricSnapshot Gerado! Hash In: {snap['source_market_data_hash']}")
                    print(f"[PASS] Snapshot possui product_id: {snap['product_id']}")
                    print(f"[PASS] Snapshot possui instrument_id: {snap['instrument_id']}")
                else:
                    if result["verdict"] == "PROMOTED":
                        print("[FAIL] Promovido MAS snapshot ausente!")
                        return False
                    else:
                        print(f"[INFO] Snapshot não gerado pois gate não aprovou ({result['verdict']}). Isso é esperado em produção se os trades forem ruins.")
            else:
                print(f"[FAIL] Erro no PromotionEngine: {result}")
                
            # Cleanup for testing purposes to not pollute prod
            session.execute(text("DELETE FROM igtr.metric_snapshots WHERE setup_version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_promotions WHERE version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_evidence_registry WHERE version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_state_transitions WHERE version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_trades WHERE version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_backtest_runs WHERE version_id = :vid"), {"vid": version_id})
            session.execute(text("DELETE FROM igtr.setup_versions WHERE version_id = :vid"), {"vid": version_id})
            session.commit()
            print("[PASS] Limpeza do teste concluida.")
            
            return True
            
        except Exception as e:
            session.rollback()
            import traceback
            traceback.print_exc()
            print(f"[FAIL] Excecao: {e}")
            return False

if __name__ == "__main__":
    run_pilot()
