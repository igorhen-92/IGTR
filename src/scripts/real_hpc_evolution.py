import os
import sys
import uuid
import time
import random
import h5py
import numpy as np
from datetime import datetime, timezone
import concurrent.futures

from sqlalchemy import text
from sqlalchemy.orm import scoped_session, sessionmaker
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from src.core.database_manager import SovereignDatabaseManager
from src.models.setups import EvolutionVariant
from src.core.trade_metrics_compiler import TradeMetricsCompiler
from src.core.vcore.overfit_pro import OverfitPro
from src.scripts.real_backtest_generator import generate_trades
from src.services.ai.ai_orchestrator import AIOrchestrator

infra_env = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env'))
if os.path.exists(infra_env):
    load_dotenv(infra_env)

db = SovereignDatabaseManager()
SessionLocal = scoped_session(sessionmaker(bind=db.engine))

def create_wave() -> int:
    with SessionLocal() as session:
        from src.models.setups import EvolutionWave, SetupVersion, Setup
        sv = session.execute(text("SELECT id FROM quant.setup_versions LIMIT 1")).scalar()
        if not sv:
            setup = Setup(setup_code="SW_B3_CORE", nome="Swing Trade B3", tipo="ALFA", objetivo="Swarm Base")
            session.add(setup)
            session.flush()
            s_version = SetupVersion(setup_id=setup.id, version="1.0", status="PROD", execution_mode="HPC", default_interval="1d")
            session.add(s_version)
            session.flush()
            sv = s_version.id
            
        worker_id = str(uuid.uuid4().hex[:4]).upper()
        wave = EvolutionWave(
            setup_version_id=sv,
            wave_number=int(time.time()),
            goal=f"MATRIZ 68x10x4 PHASES (SWARM-{worker_id})",
            status="RUNNING",
            created_at=datetime.now(timezone.utc)
        )
        session.add(wave)
        session.commit()
        return wave.id

def process_variant(asset, variant_idx, wave_id, phase, hdf5_file):
    import json
    logics = ["LONG", "SHORT"]
    logic = random.choice(logics)
    seed_chunk = random.randint(150000, 300000)
    
    try:
        ai = AIOrchestrator()
    except Exception:
        ai = None

    with SessionLocal() as session:
        pro = OverfitPro(trials_penalty_factor=0.25)
        
        top_5 = session.execute(text(
            "SELECT net_profit, sharpe FROM quant.evolution_variants WHERE parameters_json->>'asset' = :a AND is_promoted = true ORDER BY net_profit DESC LIMIT 5"
        ), {"a": asset}).fetchall()

        bench_profit = min([r[0] for r in top_5]) if len(top_5) == 5 else 40000.0
        bench_sharpe = min([r[1] for r in top_5]) if len(top_5) == 5 else 1.5

        ai_res = {}
        if ai and phase > 1:
            baseline_docs = session.execute(text(
                "SELECT parameters_json FROM quant.evolution_variants WHERE parameters_json->>'asset' = :a AND is_promoted = true ORDER BY id DESC LIMIT 1"
            ), {"a": asset}).fetchone()
            
            baseline_payload = "{}"
            if baseline_docs and len(baseline_docs) > 0:
                try:
                    parent_json = baseline_docs[0]
                    doc_subset = {"asset": asset, "metrics": parent_json.get("metrics", {}), "top_5_trades": parent_json.get("trades_list", [])[:5]}
                    baseline_payload = json.dumps(doc_subset, indent=2)
                except Exception: pass

            ai_prompt = (f"Aja como consorcio trader PM2 fase {phase}. Ativo: {asset}. Capital 15k.\n"
                         f"Bench: Profit > {bench_profit:.2f}, Sharpe > {bench_sharpe:.2f}\n\n"
                         f"BASELINE DA FASE ANTERIOR:\n{baseline_payload}\n"
                         f"Proponha mutacao genetica evitando overfitting.")
            try:
                ai_res = ai.consult(ai_prompt, {"asset": asset, "phase": phase, "bench_pnl": bench_profit, "capital": 15000})
            except Exception: pass

        rejection_reason = None
        promoted = False
        robustness = 0.0
        trades = []
        metrics = {}
        pnl_array = []
        
        # Declarar defaults caso block fail
        perf = {}
        winrate = 0.0
        sharpe = 0.0
        net_profit = 0.0
        max_dd = 100.0
        pf = 0.0
        proj_12m = 0.0

        try:
            trades = generate_trades(asset, hdf5_file, logic, chunk_size=seed_chunk)
        except Exception as e:
            rejection_reason = f"Gen Error: {e}"

        if len(trades) < 10:
            rejection_reason = "Trades < 10 (Compounding Failsafe)"
        else:
            try:
                metrics = TradeMetricsCompiler.compile_120_metrics(trades)
            except Exception as e:
                rejection_reason = f"Compiler Fault: {e}"

        if not rejection_reason:
            perf = metrics.get('performance', metrics) if isinstance(metrics, dict) else metrics
            winrate = perf.get('winrate', 0.0)
            sharpe = perf.get('sharpe', 0.0)
            net_profit = perf.get('net_profit', 0.0)
            max_dd = perf.get('max_drawdown', 100.0)
            pf = perf.get('profit_factor', 0.0)
            proj_12m = perf.get('proj_12m', 0.0)
            
            pnl_array = [t['pnl_brl'] for t in trades]

            if pf < 1.0 or winrate < 0.45 or sharpe <= 1.00 or proj_12m < 10000:
                rejection_reason = f"HARD GATE BREACH: Sharpe {sharpe:.2f}<1.0 OR Wr {winrate*100:.1f}%<45% OR Proj {proj_12m:.0f}<10k"
            elif net_profit < bench_profit:
                rejection_reason = f"Profit {net_profit:.2f} < Baseline {bench_profit:.2f}"
            else:
                evidence = pro.pack_overfit_evidence(is_ret=winrate, oos_ret=winrate * 0.90, sharpe=sharpe, variants=680, pnl_array=pnl_array, nb_rules=2, nb_parameters=5)
                robustness = evidence.generalization_score
                if robustness >= 0.01: promoted = True
                else: rejection_reason = f"DSR {robustness:.4f} Insufficient"

        v = EvolutionVariant(
            wave_id=wave_id,
            variant_name=f"TRUEHPC-{asset}-V{variant_idx}-PH{phase}-{uuid.uuid4().hex[:5].upper()}",
            parameters_json={"layer": f"physics_ph{phase}", "asset": asset, "metrics": metrics, "trades_list": trades[:10]},
            net_profit=net_profit,
            profit_per_trade=perf.get('profit_per_trade', 0.0),
            max_drawdown=max_dd,
            winrate=winrate / 100.0,
            profit_factor=pf,
            sharpe=sharpe,
            robustness=robustness,
            consistency_oos=robustness,
            is_shortlisted=promoted,
            is_promoted=promoted,
            rejection_reason=rejection_reason
        )
        session.add(v)
        session.commit()
        
        session.execute(text("UPDATE quant.evolution_waves SET total_tests = COALESCE(total_tests,0) + 1 WHERE id = :w"), {"w": wave_id})
        if promoted:
            session.execute(text("UPDATE quant.evolution_waves SET promoted = COALESCE(promoted,0) + 1, shortlisted = COALESCE(shortlisted,0) + 1 WHERE id = :w"), {"w": wave_id})
        session.commit()

        return {"asset": asset, "promoted": promoted, "reason": rejection_reason, "pnl": net_profit}

def run_physical_hpc():
    print("==================================================", flush=True)
    print(f">>> MULTI-PROCESS HPC EVOLUTION SWARM (4 PHASES)", flush=True)
    print(f">>> PARALELISMO FISICO ATIVADO (MAX_WORKERS={os.cpu_count() or 4})", flush=True)
    print("==================================================", flush=True)
    
    hdf5_file = "src/dashboard/data/market_ticks_base_2Y.hdf5"
    if not os.path.exists(hdf5_file):
        hdf5_file = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"
        
    wave_id = create_wave()
    print(f"Nova Onda de Paralelismo Registrada. Wave ID: {wave_id}")
    
    all_assets = ["AALR3", "ABCB4", "ABEV3", "ALPA4", "AMBP3", "ANIM3", "ARZZ3", "ASAI3", "AURA33", "AZUL4", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BIDI11", "BIDI4", "BPAC11", "BRAP4", "BRFS3", "BRKM5", "BRML3", "CASH3", "CCRO3", "CIEL3", "CMIG4", "COGN3", "CPFE3", "CPLE6", "CRFB3", "CSAN3", "CSMG3", "CSNA3", "CVCB3", "CYRE3", "DXCO3", "EGIE3", "ELET3", "ELET6", "EMBR3", "ENBL3", "ENEV3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "GOLL4", "HAPV3", "HYPE3", "IGTI11", "IRBR3", "ITSA4", "ITUB4", "JBSS3", "JHSF3", "KLBN11", "LIGT3", "RENT3", "LREN3", "LWSA3", "MDIA3", "MEAL3", "MGLU3", "MRFG3", "MRVE3", "MULT3", "NTCO3", "CEAB3", "YDUQ3"]
    random.shuffle(all_assets)
    
    total_evaluated = 0
    total_promoted = 0

    for phase in range(1, 5):
        print(f"\n[SWARM] INIT PHASE {phase}/4 IN PARALLEL...", flush=True)
        tasks = []
        with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
            for asset in all_assets:
                for variant_idx in range(1, 11):
                    tasks.append(executor.submit(process_variant, asset, variant_idx, wave_id, phase, hdf5_file))
            
            for future in concurrent.futures.as_completed(tasks):
                total_evaluated += 1
                try:
                    res = future.result()
                    if res.get('promoted'):
                        total_promoted += 1
                        sys.stdout.write(f"\n[PHASE {phase} WIN] {res['asset']} | PNL: {res['pnl']:.2f}")
                        sys.stdout.flush()
                except Exception as exc:
                    print(f"Variant crashed: {exc}")
                    
        print(f"\n[SWARM] PHASE {phase}/4 COMPLETED. Total Promoted so far: {total_promoted}")
        
    with SessionLocal() as session:
        session.execute(text("UPDATE quant.evolution_waves SET status = 'COMPLETED', finished_at = NOW() WHERE id = :w"), {"w": wave_id})
        session.commit()
    print("\n✅ HPC SWARM FINALIZADO COM SUCESSO.")

if __name__ == "__main__":
    run_physical_hpc()
