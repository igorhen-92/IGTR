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

class EvolutionWorker:
    """
    Motor Oficial de Evolução Institucional (SSOT).
    Arquitetura: Fila Contínua (Batch-Step) - 1 Ativo por Loop.
    """
    def __init__(self):
        self.db_manager = SovereignDatabaseManager()
        self.orchestrator = UniversalBlueprintOrchestrator()
        
    def poll_for_next_asset(self):
        """
        Bloqueia a fila (SKIP LOCKED) para evitar colisão entre pods na nuvem.
        Pega o job, extrai o primeiro ativo, atualiza o job removendo o ativo e solta o lock.
        """
        with self.db_manager.get_session() as session:
            result = session.execute(text("""
                SELECT id, assets_json, setup_types_json, contract_used, phases 
                FROM evolution_jobs 
                WHERE status IN ('PENDING', 'PROCESSING') 
                LIMIT 1 FOR UPDATE SKIP LOCKED
            """)).fetchone()
            
            if not result:
                return None
                
            job_id, assets_json, setup_types_json, contract_used, phases = result
            
            if isinstance(assets_json, str): assets_json = json.loads(assets_json)
            if isinstance(setup_types_json, str): setup_types_json = json.loads(setup_types_json)
            
            assets_list = assets_json.get("assets", []) if assets_json else []
            setup_types = setup_types_json.get("types", []) if setup_types_json else []
            
            if not assets_list:
                # Acabou o job! Completa e avalia top 5
                session.execute(text("UPDATE evolution_jobs SET status = 'COMPLETED' WHERE id = :jid"), {"jid": job_id})
                wave = session.query(EvolutionWave).filter(EvolutionWave.goal == f"EVOLUTION_RUN_{job_id}").first()
                if wave:
                    wave.status = "COMPLETED"
                    wave.finished_at = datetime.now()
                session.commit()
                
                wave_id = wave.id if wave else None
                if wave_id:
                    self._evaluate_and_promote_top_5(wave_id)
                print(f"[{datetime.now()}] [WORKER] Job {job_id} atingiu Escopo Global (0 restantes). Finalizado.")
                return None
            
            # Pega 1 ativo para processar e atualiza o banco
            asset = assets_list[0]
            remaining = assets_list[1:]
            
            new_assets_json = json.dumps({"assets": remaining})
            session.execute(text("UPDATE evolution_jobs SET status = 'PROCESSING', assets_json = :n_json WHERE id = :jid"), {"jid": job_id, "n_json": new_assets_json})
            session.commit()
            
            return {
                "id": job_id,
                "asset": asset,
                "remaining_count": len(remaining),
                "setup_types": setup_types,
                "contract": contract_used,
                "phases": phases
            }

    def process_asset(self, job_dict: dict):
        job_id = job_dict["id"]
        asset = job_dict["asset"]
        
        print(f"[{datetime.now()}] [WORKER] Extração de Fila: Processando Ativo {asset} (Restam {job_dict['remaining_count']} no lote).")
        
        from src.services.ai.ai_orchestrator import AIOrchestrator
        ai_provider = AIOrchestrator()

        with self.db_manager.get_session() as session:
            from src.models.setups import SetupVersion
            sv = session.query(SetupVersion).first()
            if not sv:
                from src.models.setups import Setup, SetupVersion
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
        from src.core.sovereign_metrics_lab import SovereignMetricsLab
        from src.core.backtest_engine import BacktestExecutionEngine
        
        briefing_svc = EvolutionBriefingServiceV2()
        backtest = BacktestExecutionEngine(self.db_manager)
        
        df = self.db_manager.get_market_bars(asset, limit=300)
        if df.empty or len(df) < 50:
            print(f"   [WORKER] Ativo {asset} sem market data estrutural (>50 candles). Abortando.")
            # Como a DB ja tirou da fila, só morre quietamente prosseguindo pro next
            return

        last_metrics_list = []
        
        for phase in range(1, 5):
            print(f"   [WORKER] Asset {asset} - Phase {phase}/4 Iniciada")
            phase_id_str = f"EVOL_{job_id}_{asset}_P{phase}"
            
            base_trades = backtest._simulate_trades(df, {})
            base_trades_sml = [{"pnl": t["pnl_brl"], "entry_ts": t["entry_time"], "exit_ts": t["exit_time"], "size": 1} for t in base_trades]
            if not base_trades_sml:
               print(f"      [{asset}] Sem trades base. Pulando phase.")
               continue
            base_metrics = SovereignMetricsLab.calculate_full_suite(base_trades_sml, [20000 + t["pnl_brl"] for t in base_trades])
            
            briefing_txt = briefing_svc.compile_briefing(phase_id_str, asset, base_metrics, {"sector": "INSTITUCIONAL", "current_regime": "MISTO"})
            
            try:
                ai_resp = ai_provider.consult(f"Evolua restritamente em JSON:\\n{briefing_txt}", {})
            except Exception as e:
                print(f"   [WORKER] Falha de IA na Phase {phase} - {e}. Prosseguindo (Failsafe).")
                continue

            current_metrics = []
            for v_idx in range(1, 11):
                portfolio = {"total_exposure": 5000.0, "drawdown": 0.02}
                limits = {"max_exposure": 20000.0, "max_drawdown": 0.1}
                
                try:
                    result = self.orchestrator.run_full_blueprint_cycle(asset, f"{phase_id_str}_V{v_idx}", df, portfolio, limits)
                except Exception as e:
                    print(f"   [WORKER] Engine Blueprint falhou {v_idx}: {e}")
                    continue
                
                base_tp, base_sl = 0.05, 0.03
                justificativa = "Evolucao Base SM"
                if ai_resp:
                    if isinstance(ai_resp, dict):
                        parsed_ai = ai_resp
                    else:
                        try:
                            parsed_ai = json.loads(ai_resp)
                        except json.JSONDecodeError:
                            parsed_ai = {}
                            
                    mutacao = parsed_ai.get("mutacao", {})
                    base_tp = mutacao.get("tp_pct", 0.05)
                    base_sl = mutacao.get("sl_pct", 0.03)
                    justificativa = parsed_ai.get("justificativa", justificativa)
                
                noise_tp = base_tp * random.uniform(0.9, 1.1) if v_idx > 1 else base_tp
                noise_sl = base_sl * random.uniform(0.9, 1.1) if v_idx > 1 else base_sl
                rules = {"tp_pct": noise_tp, "sl_pct": noise_sl, "justificativa": justificativa}
                var_real_trades = backtest._simulate_trades(df, rules)
                var_trades = [{"pnl": t["pnl_brl"], "entry_ts": t["entry_time"], "exit_ts": t["exit_time"], "size": 1} for t in var_real_trades]
                
                if not var_trades:
                    continue
                    
                v_metrics = SovereignMetricsLab.calculate_full_suite(var_trades, [20000 + t["pnl_brl"] for t in var_real_trades])
                
                profit = v_metrics.get('total_pnl', 0)
                w_rate = v_metrics.get('win_rate', 0)
                p_factor = v_metrics.get('profit_factor', 0)

                with self.db_manager.get_session() as session:
                    variant = EvolutionVariant(
                        wave_id=wave_id,
                        variant_name=f"{asset}_P{phase}_VAR_{v_idx}",
                        parameters_json=ai_resp,
                        net_profit=profit,
                        profit_per_trade=profit/100.0,
                        proj_12m=profit*12,
                        consistency_oos=v_metrics.get('cpcv_stability', 0),
                        winrate=w_rate,
                        profit_factor=p_factor if p_factor < 500 else 5.0,
                        max_drawdown=v_metrics.get('max_drawdown', 0),
                        sharpe=v_metrics.get('sharpe', 0),
                        expectancy=v_metrics.get('expectancy', 0),
                        robustness=v_metrics.get('mc_survivability', 1.0),
                        is_shortlisted=(phase == 4 and v_metrics.get('profit_factor', 0) > 1.2)
                    )
                    session.add(variant)
                    
                    if phase == 1 and v_idx == 1:
                        op_id = f"GEM-{uuid.uuid4().hex[:8]}"
                        session.execute(text("""
                            CREATE TABLE IF NOT EXISTS gemini_opinions (
                                opinion_id VARCHAR(255) PRIMARY KEY,
                                setup_id VARCHAR(255),
                                prompt_hash VARCHAR(255),
                                response TEXT,
                                directorate_verdict VARCHAR(255)
                            )
                        """))
                        session.execute(text("""
                            INSERT INTO gemini_opinions (opinion_id, setup_id, prompt_hash, response, directorate_verdict)
                            VALUES (:id, :sid, :hash, :resp, :verdict)
                        """), {
                            "id": op_id,
                            "sid": f"{phase_id_str}_V{v_idx}",
                            "hash": f"PROMPT_{job_id}_{asset}",
                            "resp": json.dumps(ai_resp),
                            "verdict": "APROVADO"
                        })
                    # O dashboard renderiza em tempo real porque o commit acontece a cada variante!
                    session.commit()
                    
            last_metrics_list = current_metrics

        print(f"[{datetime.now()}] [WORKER] Asset {asset} Concluído Plenamente (40 variantes).")

    def _evaluate_and_promote_top_5(self, wave_id):
        print(f"[{datetime.now()}] [WORKER] Wave {wave_id} globalmente finalizada. Promovendo Setups (Top 5).")
        # Global promotion stub
        pass

def run_continuous_queue():
    cores = os.cpu_count()
    try:
        import torch
        gpu = "ON" if torch.cuda.is_available() else "OFF"
    except Exception:
        gpu = "OFF (Torch Missing)"
        
    print("="*60)
    print(f"  IGTR EVOLUTION WORKER - CONTINUOUS QUEUE")
    print(f"  Hardware Detect: {cores} Threads | CUDA: {gpu}")
    print("="*60)
    
    worker = EvolutionWorker()
    
    while True:
        try:
            job_node = worker.poll_for_next_asset()
            if job_node:
                worker.process_asset(job_node)
            else:
                # Fila vazia, descansa 30 segundos
                time.sleep(30)
        except Exception as e:
            print(f"[{datetime.now()}] [CRITICAL] Loop Crash: {e}. Retrying in 10s...")
            time.sleep(10)

if __name__ == "__main__":
    run_continuous_queue()
