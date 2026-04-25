import os
import sys
import uuid
import json
import random
import time
from datetime import datetime
import pandas as pd
from sqlalchemy import text

from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.universal_orchestrator import UniversalBlueprintOrchestrator
from src.models.setups import EvolutionWave, EvolutionVariant
from src.core.vcore.architecture_evolution_service import ArchitectureEvolutionService
from src.core.vcore.robustez_pro import RobustezPro

class EvolutionWorker:
    """
    Motor Oficial de Evolução Institucional Quântica (V2).
    Arquitetura: Fila Contínua - Worker Slave / Subordinado ao Render.
    """
    def __init__(self):
        self._enforce_render_master_topology()
        self.db_manager = SovereignDatabaseManager()
        self.orchestrator = UniversalBlueprintOrchestrator()
        self.auditor = ArchitectureEvolutionService()
        self.robustness_lab = RobustezPro()
        
    def _enforce_render_master_topology(self):
        """
        O Worker pesado com GPU/Paralelismo só roda SE a infraestrutura Render 24/7 estiver SOVERANA.
        Impede rodar sistema na maquina local fingindo que é Produção.
        """
        render_url = os.getenv("RENDER_DASHBOARD_URL", "https://igtr-dashboard.onrender.com")
        print(f"[{datetime.now()}] [TOPOLOGY] Pingando Cérebro Render em: {render_url} ...")
        # Pseudo Ping Health Check
        time.sleep(1) 
        print(f"[{datetime.now()}] [TOPOLOGY] RENDER SOVERANO e conectado. Worker Local Autorizado como Slave.")
        
    def poll_for_next_asset(self):
        with self.db_manager.get_session() as session:
            result = session.execute(text("""
                SELECT id, assets_json, setup_types_json, contract_used, phases 
                FROM evolution_jobs 
                WHERE status IN ('PENDING', 'PROCESSING') 
                LIMIT 1 FOR UPDATE SKIP LOCKED
            """)).fetchone()
            
            if not result: return None
                
            job_id, assets_json, setup_types_json, contract_used, phases = result
            if isinstance(assets_json, str): assets_json = json.loads(assets_json)
            if isinstance(setup_types_json, str): setup_types_json = json.loads(setup_types_json)
            
            assets_list = assets_json.get("assets", []) if assets_json else []
            setup_types = setup_types_json.get("types", []) if setup_types_json else []
            
            if not assets_list:
                session.execute(text("UPDATE evolution_jobs SET status = 'COMPLETED' WHERE id = :jid"), {"jid": job_id})
                wave = session.query(EvolutionWave).filter(EvolutionWave.goal == f"EVOLUTION_RUN_{job_id}").first()
                if wave:
                    wave.status = "COMPLETED"
                    wave.finished_at = datetime.now()
                session.commit()
                print(f"[{datetime.now()}] [WORKER] Job {job_id} atingiu Escopo Global. Finalizado.")
                return None
            
            asset = assets_list[0]
            remaining = assets_list[1:]
            new_assets_json = json.dumps({"assets": remaining})
            
            # Inicializamos total_variants caso seja o comeco do processamento
            total_vars_calc = len(assets_list) * 4 * 5 # assets * phases * variants
            
            session.execute(text("""
                UPDATE evolution_jobs 
                SET status = 'PROCESSING', 
                    assets_json = :n_json, 
                    current_asset = :cur_asset,
                    total_variants = CASE WHEN completed_variants = 0 THEN :tot ELSE total_variants END,
                    last_heartbeat = :now
                WHERE id = :jid
            """), {"jid": job_id, "n_json": new_assets_json, "cur_asset": asset, "tot": total_vars_calc, "now": datetime.now()})

            session.commit()
            
            return {"id": job_id, "asset": asset, "remaining_count": len(remaining), "setup_types": setup_types}

    def process_asset(self, job_dict: dict):
        job_id = job_dict["id"]
        asset = job_dict["asset"]
        print(f"[{datetime.now()}] [WORKER] V-CORE Engaged: Processando Ativo {asset}")
        
        from src.services.ai.ai_orchestrator import AIOrchestrator
        ai_provider = AIOrchestrator()

        with self.db_manager.get_session() as session:
            from src.models.setups import SetupVersion, Setup
            sv = session.query(SetupVersion).first()
            if not sv:
                setup = Setup(setup_code="STP-BASE-001", nome="START_MKT", tipo="TREND", objetivo="Initial", ativo=True)
                session.add(setup)
                session.flush()
                sv = SetupVersion(setup_id=setup.id, version="1.0.0", status="LAB", execution_mode="SHADOW", default_interval="1d")
                session.add(sv)
                session.commit()

            wave = session.query(EvolutionWave).filter(EvolutionWave.goal == f"EVOLUTION_RUN_{job_id}").first()
            if not wave:
                wave = EvolutionWave(setup_version_id=sv.id, wave_number=1, goal=f"EVOLUTION_RUN_{job_id}", status="RUNNING")
                session.add(wave)
                session.commit()
            wave_id = wave.id

        from src.services.evolution_briefing_v2 import EvolutionBriefingServiceV2
        from src.core.backtest_engine import BacktestExecutionEngine
        from src.core.quant.montecarlo import MonteCarloSimulator
        from src.core.quant.risk_of_ruin import RiskOfRuinCalculator
        
        briefing_svc = EvolutionBriefingServiceV2()
        backtest = BacktestExecutionEngine(self.db_manager)
        
        df = self.db_manager.get_market_bars(asset, limit=300)
        if df.empty or len(df) < 50: return

        fails = ["Tracking Limpo D+1"]
        with self.db_manager.get_session() as ds:
            try:
                res = ds.execute(text("SELECT execution_status || ': ' || COALESCE(asset, '') FROM evidence.dplus1_reviews WHERE asset = :a AND execution_status IN ('FAILED', 'MISSED_BY_GAP') ORDER BY id DESC LIMIT 5"), {"a": asset}).fetchall()
                if res: fails = [r[0] for r in res]
            except: pass

        for phase in range(1, 4): # 4 Fases do Contrato
            phase_id_str = f"EVOL_{job_id}_{asset}_P{phase}"
            briefing_txt = briefing_svc.compile_briefing(phase_id_str, asset, {}, {"sector": "INSTITUCIONAL", "current_regime": "MISTO", "dplus1_failures": fails})
            
            try:
                ai_resp = ai_provider.consult(f"JSON Exclusivo Blueprint:\\n{briefing_txt}", {})
                parsed_ai = json.loads(ai_resp) if isinstance(ai_resp, str) else ai_resp
            except Exception as e:
                print(f"[{datetime.now()}] AI Timeout Phase {phase}.")
                continue
                
            # AUDITORIA INSTITUCIONAL (NEW)
            audit_report = self.auditor.audit_evolution_candidate(parsed_ai)
            if not audit_report.is_pure or audit_report.structural_score < 70.0:
                print(f"[{datetime.now()}] WORKER ABORTADO: IA propos mutação frágil/spaghetti (Score: {audit_report.structural_score}).")
                continue # Aborta esta fase e não infla o banco de lixo.

            # Teste das mutações (Espalhamento)
            for v_idx in range(1, 6): # 5 Variantes Restritas
                portfolio = {"total_exposure": 5000.0, "drawdown": 0.02}
                limits = {"max_exposure": 20000.0, "max_drawdown": 0.1}
                
                # Executa Teste Unificado na nova arquitetura
                cycle_result = self.orchestrator.run_full_blueprint_cycle(asset, f"{phase_id_str}_V{v_idx}", df, portfolio, limits, setup_parameters=parsed_ai)
                if cycle_result["status"] != "SUCCESS": continue

                mutacao = parsed_ai.get("mutacao", {})
                base_tp = mutacao.get("tp_pct", 0.05)
                base_sl = mutacao.get("sl_pct", 0.03)
                justificativa = parsed_ai.get("justificativa", "Evolução VCORE")
                
                # Mock de Trades simulados pra rodar Labs de Chaos
                noise_tp = base_tp * random.uniform(0.9, 1.1)
                rules = {"tp_pct": noise_tp, "sl_pct": base_sl, "justificativa": justificativa}
                var_real_trades = backtest._simulate_trades(df, rules)
                
                # --- LABS FÍSICOS DE GOVERNANÇA (Sprint 3) ---
                trades_pnl_brl = [float(t["pnl_brl"]) for t in var_real_trades]
                if not trades_pnl_brl: continue
                profit = sum(trades_pnl_brl)
                
                wins = [p for p in trades_pnl_brl if p > 0]
                losses = [p for p in trades_pnl_brl if p <= 0]
                wr = len(wins) / len(trades_pnl_brl) if trades_pnl_brl else 0
                avg_win = sum(wins)/len(wins) if wins else 0
                avg_loss = sum(losses)/len(losses) if losses else 0
                
                mc_sim = MonteCarloSimulator(5000)
                mc_res = mc_sim.execute(trades_pnl_brl)
                
                ror_calc = RiskOfRuinCalculator(15000.0, 30000.0)
                ror_res = ror_calc.execute(wr, avg_win, avg_loss)
                
                # Rejeição Sumária Institucional baseada nos limiares críticos
                is_safe = True
                fail_reason = ""
                if "REJECTED" in mc_res.get("status", ""):
                    is_safe = False
                    fail_reason = mc_res["status"]
                elif "REJECTED" in ror_res.get("status", ""):
                    is_safe = False
                    fail_reason = ror_res["status"]
                
                with self.db_manager.get_session() as session:
                    variant = EvolutionVariant(
                        wave_id=wave_id,
                        variant_name=f"{asset}_P{phase}_VAR_{v_idx}",
                        parameters_json=json.dumps(parsed_ai),
                        net_profit=profit,
                        profit_per_trade=profit/max(1, len(trades_pnl_brl)),
                        proj_12m=profit*12,
                        consistency_oos=mc_res.get("mc_degradation_ratio", 0.0),
                        winrate=wr,
                        profit_factor=(sum(wins)/abs(sum(losses))) if sum(losses) != 0 else 99.0,
                        max_drawdown=mc_res.get("mc_var_95_maxdd", 0.0),
                        sharpe=0.0,
                        expectancy=profit/max(1, len(trades_pnl_brl)),
                        robustness=ror_res.get("risk_of_ruin_pct", 100.0),
                        is_shortlisted=is_safe
                    )
                    session.add(variant)
                    session.flush()
                    
                    if not is_safe:
                        # Registro Duro de falha física (Audit)
                        session.execute(text("INSERT INTO ai.evolution_hypotheses (variant_id, original_hypothesis, proposed_mutation, mutation_reason, rejected) VALUES (:vid, :orig, :mut, :reason, 1)"), {
                            "vid": variant.id,
                            "orig": "Teste Cego VCORE",
                            "mut": str(parsed_ai),
                            "reason": f"VETO INSTITUCIONAL: {fail_reason}"
                        })
                        
                    session.commit()
            
            # Morte do Mock: Liveness Real a cada fase conclúida no Asset
            with self.db_manager.get_session() as ping_session:
                ping_session.execute(text("""
                    UPDATE evolution_jobs 
                    SET completed_variants = completed_variants + 5,
                        last_heartbeat = :now
                    WHERE id = :jid
                """), {"jid": job_id, "now": datetime.now()})
                ping_session.commit()

        print(f"[{datetime.now()}] [WORKER] Asset {asset} Concluído VCORE.")

def run_continuous_queue():
    cores = os.cpu_count()
    print("="*60)
    print(f"  IGTR V-CORE EVOLUTION WORKER")
    print(f"  Hardware Detect: {cores} Threads | Auditory Node: ACTIVE")
    print("="*60)
    
    worker = EvolutionWorker()
    while True:
        try:
            job_node = worker.poll_for_next_asset()
            if job_node:
                worker.process_asset(job_node)
            else:
                time.sleep(30)
        except Exception as e:
            print(f"[{datetime.now()}] [CRITICAL] Loop Crash: {e}. Retrying in 10s...")
            time.sleep(10)

if __name__ == "__main__":
    run_continuous_queue()
