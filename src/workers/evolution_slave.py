import os
import sys
import uuid
import json
import random
from datetime import datetime
import pandas as pd
from sqlalchemy import text

from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.core.universal_orchestrator import UniversalBlueprintOrchestrator
from src.models.setups import EvolutionWave, EvolutionVariant

class EvolutionSlave:
    """
    Processador Pesado Local.
    Soberania do Render: Este script NÃO decide nada. 
    Ele apenas consulta o DB por jobs PENDING, executa o processamento pesado e retorna os resultados.
    """
    def __init__(self):
        self.db_manager = SovereignDatabaseManager()
        self.orchestrator = UniversalBlueprintOrchestrator()
        
    def poll_for_jobs(self):
        print(f"[{datetime.now()}] [SLAVE] Buscando jobs no Render-Brain via SQL BRUTO...")
        with self.db_manager.get_session() as session:
            # SQL RAW exigido e para evitar metadata clash
            result = session.execute(text("SELECT id, assets_json, setup_types_json, contract_used, phases FROM evolution_jobs WHERE status IN ('PENDING', 'PROCESSING') LIMIT 1")).fetchone()
            if not result:
                print("   [SLAVE] Nenhum job pendente ou em processamento.")
                return None
            job_id, assets_json, setup_types_json, contract_used, phases = result
            
            # Tratamento para JSON dict vs str fallback se o BD for SQLite antigo
            if isinstance(assets_json, str): assets_json = json.loads(assets_json)
            if isinstance(setup_types_json, str): setup_types_json = json.loads(setup_types_json)
            
            
            return {
                "id": job_id,
                "assets": assets_json.get("assets", []) if assets_json else [],
                "setup_types": setup_types_json.get("types", []) if setup_types_json else [],
                "contract": contract_used,
                "phases": phases
            }

    def execute_job(self, job_dict: dict):
        job_id = job_dict["id"]
        assets = job_dict["assets"]
        types = job_dict["setup_types"]
        
        # Hardware Detect
        try:
            import torch
            gpu = "ON" if torch.cuda.is_available() else "OFF"
        except ImportError:
            gpu = "OFF (Torch Not Installed)"
        cores = os.cpu_count()
        print(f"[{datetime.now()}] [EVOLUTION_WORKER] Hardware: {cores} CPU Cores | CUDA: {gpu}")
        print(f"[{datetime.now()}] [EVOLUTION_WORKER] Retomando Job Oficial {job_id}")
        
        if not assets:
            print(f"   [WORKER] Job {job_id} atingiu Escopo Global (0 restantes). Finalizando...")
            with self.db_manager.get_session() as session:
                session.execute(text("UPDATE evolution_jobs SET status = 'COMPLETED' WHERE id = :jid"), {"jid": job_id})
                
                wave = session.query(EvolutionWave).filter(EvolutionWave.goal == f"EVOLUTION_RUN_{job_id}").first()
                if wave:
                    wave.status = "COMPLETED"
                    wave.finished_at = datetime.now()
                session.commit()
                wave_id = wave.id if wave else None
                
            if wave_id:
                # Na hora de avaliar o job concluido, a gente pode listar os ativos totais, mas a funcao abaixo pode pegar de todos os promovidos.
                self._evaluate_and_promote_top_5(wave_id, ["WEGE3", "BBDC4", "BBAS3", "VALE3", "PETR4", "B3SA3"])
            return

        # Batch Step: PEGA APENAS 1 ATIVO
        asset = assets[0]
        remaining_assets = assets[1:]
        
        print(f"   [WORKER] Lote Ativo: Batch Step para -> {asset} (Restam {len(remaining_assets)}).")
        
        from src.services.ai.ai_orchestrator import AIOrchestrator
        ai_provider = AIOrchestrator()

        with self.db_manager.get_session() as session:
            from src.models.setups import SetupVersion
            sv = session.query(SetupVersion).first()
            if not sv:
                from src.models.setups import Setup, SetupVersion, MetricContract
                setup = Setup(setup_code="STP-BASE-001", nome="MOCK_START", tipo="TREND", objetivo="Initial Mock", ativo=True)
                session.add(setup)
                session.flush()
                sv = SetupVersion(setup_id=setup.id, version="1.0.0", status="LAB", execution_mode="SHADOW", default_interval="1d")
                session.add(sv)
                session.commit()

            wave = EvolutionWave(setup_version_id=sv.id, wave_number=1, goal=f"EVOLUTION_RUN_{job_id}", status="RUNNING")
            session.add(wave)
            session.commit()
            wave_id = wave.id

        total_execucao = 0
        
        from src.services.evolution_briefing_v2 import EvolutionBriefingServiceV2
        from src.core.sovereign_metrics_lab import SovereignMetricsLab
        from src.core.backtest_engine import BacktestExecutionEngine
        
        briefing_svc = EvolutionBriefingServiceV2()
        backtest = BacktestExecutionEngine(self.db_manager)
        
        # INICIO DO PROCESSAMENTO INDIVIDUAL
        df = self.db_manager.get_market_bars(asset, limit=300)
        if df.empty or len(df) < 50:
            print(f"   [WORKER] Ativo {asset} sem dados suficientes (>50 candles). Ignorando testes visuais.")
        else:

            last_metrics_list = []
            
            for phase in range(1, 5):
                print(f"   [WORKER] Asset {asset} - Phase {phase}/4 Iniciada")
                phase_id_str = f"EVOL_{job_id}_{asset}_P{phase}"
                
                # Baseline REAL using logic from Backtest Engine
                base_trades = backtest._simulate_trades(df, {})
                base_trades_sml = [{"pnl": t["pnl_brl"], "entry_ts": t["entry_time"], "exit_ts": t["exit_time"], "size": 1} for t in base_trades]
                if not base_trades_sml:
                   print("SEM TRADES BASE")
                   continue
                base_metrics = SovereignMetricsLab.calculate_full_suite(base_trades_sml, [20000 + t["pnl_brl"] for t in base_trades])
                
                # Geração de Briefing (Camada B)
                briefing_txt = briefing_svc.compile_briefing(phase_id_str, asset, base_metrics, {"sector": "INSTITUCIONAL", "current_regime": "MISTO"})
                
                # Roteamento JSON Estrito (Camada C)
                try:
                    ai_resp = ai_provider.consult(f"Evolua restritamente em JSON:\\n{briefing_txt}", {})
                except Exception as e:
                    print(f"   [FAILSAFE-BLOCK] GeminiProvider falhou na Fase {phase}: {e}")
                    continue

                # Variantes Run
                current_metrics = []
                for v_idx in range(1, 11):
                    portfolio = {"total_exposure": 5000.0, "drawdown": 0.02}
                    limits = {"max_exposure": 20000.0, "max_drawdown": 0.1}
                    
                    try:
                        result = self.orchestrator.run_full_blueprint_cycle(asset, f"{phase_id_str}_V{v_idx}", df, portfolio, limits)
                    except Exception as e:
                        print(f"   [FAILSAFE-BLOCK] Blueprint engine falhou var {v_idx}: {e}")
                        continue
                    
                    total_execucao += 1
                    status_ok = result.get('status') == 'SUCCESS'
                    
                    import json
                    import random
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
                    
                    # LLM dita a mutacao EXATA, e aplicamos um micro-jitter sem linearidade previsivel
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
                        session.commit()
                        
                last_metrics_list = current_metrics

        # UPDATING JOB ASSETS LOTE PÓS-PROCESSAMENTO
        with self.db_manager.get_session() as session:
            new_assets_json = json.dumps({"assets": remaining_assets})
            session.execute(text("UPDATE evolution_jobs SET assets_json = :n_json, status = 'PROCESSING' WHERE id = :jid"), {"n_json": new_assets_json, "jid": job_id})
            session.commit()

        print(f"[{datetime.now()}] [WORKER] Asset {asset} Concluído. Fila Restante: {len(remaining_assets)}.")

    def _evaluate_and_promote_top_5(self, wave_id, assets):
        from src.core.env_manager import EnvManager
        import json
        import os
        from sqlalchemy import text
        from datetime import datetime
        
        filepath = os.path.join(EnvManager.DATA_PATH, "setups_prod.json")
        prod_data = []
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                prod_data = json.load(f)
                
        with self.db_manager.get_session() as session:
            for asset in assets:
                asset_setups = [s for s in prod_data if s.get("asset") == asset and s.get("status", "") != "ARCHIVED"]
                asset_setups.sort(key=lambda x: x.get("metrics", {}).get("profit_factor", 0), reverse=True)
                
                vaga_livre = len(asset_setups) < 5
                pior_pf_do_top5 = 0
                if not vaga_livre:
                    pior_pf_do_top5 = asset_setups[4].get("metrics", {}).get("profit_factor", 0)
                
                res = session.execute(text(
                    "SELECT * FROM quant.evolution_variants WHERE wave_id = :w AND is_shortlisted = true AND variant_name LIKE :asset"
                ), {"w": wave_id, "asset": f"{asset}_%"}).fetchall()
                
                for row in res:
                    v_dict = dict(row._mapping)
                    v_pf = v_dict.get("profit_factor", 0)
                    
                    if vaga_livre or v_pf > pior_pf_do_top5:
                        session.execute(text("UPDATE quant.evolution_variants SET is_promoted = true WHERE id = :vid"), {"vid": v_dict["id"]})
                        
                        if not vaga_livre:
                            setup_derrotado_id = asset_setups[4]["id"]
                            for s in prod_data:
                                if s["id"] == setup_derrotado_id:
                                    s["status"] = "ARCHIVED"
                                    break
                                    
                        new_setup = {
                            "id": v_dict["variant_name"],
                            "asset": asset,
                            "type": "SWING",
                            "status": "ON",
                            "timeframe": "1D",
                            "version": "14.7",
                            "metrics": {
                                "winrate": float(v_dict.get("winrate", 0)),
                                "profit_factor": float(v_dict.get("profit_factor", 0)),
                                "expected_payoff": float(v_dict.get("expectancy", 0)),
                                "total_trades": 50,
                                "max_drawdown": float(v_dict.get("max_drawdown", 0))
                            },
                            "parameters": v_dict.get("parameters_json", {}),
                            "created_at": datetime.now().isoformat(),
                            "has_trades_physical": False,
                            "trade_count": 0,
                            "projected_yield_12m": float(v_dict.get("proj_12m", 0))
                        }
                        prod_data.append(new_setup)
                        
                        asset_setups = [s for s in prod_data if s.get("asset") == asset and s.get("status", "") != "ARCHIVED"]
                        asset_setups.sort(key=lambda x: x.get("metrics", {}).get("profit_factor", 0), reverse=True)
                        vaga_livre = len(asset_setups) < 5
                        if not vaga_livre:
                            pior_pf_do_top5 = asset_setups[4].get("metrics", {}).get("profit_factor", 0)
            
            session.commit()
            
            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(prod_data, f, indent=4)
            except Exception as e:
                print(f"[SLAVE] Erro ao salvar setbacks rankeados: {e}")

if __name__ == "__main__":
    slave = EvolutionSlave()
    job = slave.poll_for_jobs()
    if job:
        slave.execute_job(job)
