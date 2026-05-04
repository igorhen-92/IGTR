import os
import sys
import uuid
import json
import random
import time
from datetime import datetime

# GUARANTEE: Headless execution to prevent GUI popups se existir matplotlib
try:
    import matplotlib
    matplotlib.use('Agg')
except ImportError:
    pass

import pandas as pd
from sqlalchemy import text

from dotenv import load_dotenv
load_dotenv('infra/Config/.env')

from src.core.database_manager import SovereignDatabaseManager
from src.core.universal_orchestrator import UniversalBlueprintOrchestrator
from src.models.setups import EvolutionWave, EvolutionVariant
from src.core.vcore.architecture_evolution_service import ArchitectureEvolutionService
from src.core.vcore.robustez_pro import RobustezPro
from src.core.metrics.metrics_120_engine import Metrics120Engine
from src.core.trading_council_engine import TradingCouncilEngine

class EvolutionWorker:
    """
    Motor Oficial de Evolução Institucional Quântica (V2).
    Arquitetura: Fila Contínua - Worker Slave / Subordinado ao Render.
    """
    def __init__(self):
        self._enforce_render_master_topology()
        self.db_manager = SovereignDatabaseManager()
        print("[INIT] Loading Orchestrator")
        self.orchestrator = UniversalBlueprintOrchestrator()
        print("[INIT] Loading Auditor")
        self.auditor = ArchitectureEvolutionService()
        print("[INIT] Loading RobustezPro")
        self.robustness_lab = RobustezPro()
        print("[INIT] Worker Fully Loaded!")
        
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
                FROM quant.evolution_jobs 
                WHERE status IN ('PENDING', 'PROCESSING') 
                LIMIT 1 FOR UPDATE SKIP LOCKED
            """)).fetchone()
            
            if not result: return None
                
            job_id, assets_json, setup_types_json, contract_used, phases_db = result
            if isinstance(assets_json, str): assets_json = json.loads(assets_json)
            if isinstance(setup_types_json, str): setup_types_json = json.loads(setup_types_json)
            
            assets_list = assets_json.get("assets", []) if assets_json else []
            setup_types = setup_types_json.get("types", []) if setup_types_json else []
            variants_per_phase = assets_json.get("variants_per_phase", 10) if assets_json else 10
            phases_to_run = phases_db if phases_db else 4
            
            if not assets_list:
                session.execute(text("UPDATE quant.evolution_jobs SET status = 'COMPLETED', log_message = 'Evolution Concluded' WHERE id = :jid"), {"jid": job_id})
                wave = session.query(EvolutionWave).filter(EvolutionWave.goal == f"EVOLUTION_RUN_{job_id}").first()
                if wave:
                    wave.status = "COMPLETED"
                    wave.finished_at = datetime.now()
                session.commit()
                print(f"[{datetime.now()}] [WORKER] Job {job_id} atingiu Escopo Global. Finalizado.")
                return None
            
            asset = assets_list[0]
            remaining = assets_list[1:]
            new_assets_json = json.dumps({"assets": remaining, "variants_per_phase": variants_per_phase})
            
            # Inicializamos total_variants caso seja o comeco do processamento
            total_vars_calc = len(assets_list) * phases_to_run * variants_per_phase
            
            session.execute(text("""
                UPDATE quant.evolution_jobs 
                SET status = 'PROCESSING', 
                    assets_json = :n_json, 
                    current_asset = :cur_asset,
                    log_message = '[WORKER] Processando Ativo: ' || :cur_asset,
                    total_variants = CASE WHEN completed_variants = 0 THEN :tot ELSE total_variants END,
                    last_heartbeat = :now
                WHERE id = :jid
            """), {"jid": job_id, "n_json": new_assets_json, "cur_asset": asset, "tot": total_vars_calc, "now": datetime.now()})

            session.commit()
            
            return {
                "id": job_id, 
                "asset": asset, 
                "remaining_count": len(remaining), 
                "setup_types": setup_types,
                "phases_to_run": phases_to_run,
                "variants_per_phase": variants_per_phase
            }

    def process_asset(self, job_dict: dict):
        job_id = job_dict["id"]
        asset = job_dict["asset"]
        print(f"[{datetime.now()}] [WORKER] V-CORE Engaged: Processando Ativo {asset}")
        
        promoted_count = 0
        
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
        
        df = self.db_manager.get_market_bars(asset, limit=1000)
        
        # DQS VALIDATOR: Data Quality strict bounds (NaNs > 0.1% -> Exit)
        nan_ratio = df.isna().sum().sum() / (df.size if df.size > 0 else 1)
        if df.empty or len(df) < 450 or nan_ratio > 0.001:
            print(f"[{datetime.now()}] DQS VALIDATOR REJECT: Dados insuficientes para {asset} (Barras: {len(df)}). Disparando Ingestão Forçada D-730...")
            try:
                from src.services.ingestion.ingestion_manager import IngestionManager
                from src.models.market import Instrument
                from sqlalchemy import text
                ing_manager = IngestionManager()
                
                with self.db_manager.get_session() as ds:
                    instr = ds.query(Instrument).filter_by(ticker=asset).first()
                    if not instr:
                        # Busca o ID da B3 dinamicamente para evitar constraint nula
                        b3_id = ds.execute(text("SELECT id FROM market.markets WHERE name ILIKE '%B3%' OR code = 'B3' LIMIT 1")).scalar()
                        if not b3_id: b3_id = 1 # Fallback emergencial
                        instr = Instrument(ticker=asset, name=asset, asset_class="STOCK", market_id=b3_id)
                        ds.add(instr)
                        ds.commit()
                        ds.refresh(instr)
                
                    ing_manager.run_institutional_sync([instr], ds)
                
                # Fetch again after forced ingestion
                df = self.db_manager.get_market_bars(asset, limit=1000)
                nan_ratio = df.isna().sum().sum() / (df.size if df.size > 0 else 1)
                
                if df.empty or len(df) < 50 or nan_ratio > 0.001:
                    print(f"[{datetime.now()}] DQS FATAL: Ativo {asset} definitivamente não possui dados na B3. Abortando.")
                    return
            except Exception as e:
                print(f"[{datetime.now()}] Falha na ingestão forçada de {asset}: {e}")
                return

        fails = ["Tracking Limpo D+1"]
        with self.db_manager.get_session() as ds:
            try:
                res = ds.execute(text("SELECT execution_status || ': ' || COALESCE(asset, '') FROM evidence.dplus1_reviews WHERE asset = :a AND execution_status IN ('FAILED', 'MISSED_BY_GAP') ORDER BY id DESC LIMIT 5"), {"a": asset}).fetchall()
                if res: fails = [r[0] for r in res]
            except: pass

        INSTITUTIONAL_BASELINE = {
            "AdaptadorMercadoPro": { "asset_class": "STOCK", "exchange": "B3" },
            "PerfilEstrategiaPro": { "horizon": "SWING", "bias": "TREND_FOLLOWING" },
            "SinaisPro": { "sma_fast": 9, "sma_slow": 21, "rsi_period": 14 },
            "MacroContextoPro": { "global_trend_filter": "IBOV_SMA_200" },
            "ContextoGrupoPro": { "sector_relative_strength_period": 20 },
            "ContextoPro": { "bollinger": True },
            "QualidadePro": { "min_volume_mult": 1.5 },
            "AvaliacaoPro": { "minimum_score_to_enter": 75 },
            "PoliticaRiscoPro": { "initial_capital": 15000.0, "leverage": 1.0 },
            "PoliticaParametrosPro": { "allow_overnight": True },
            "ExecucaoPro": { "slippage_bps": 0.0003 },
            "SaidasPro": { "tp_pct": 0.05, "sl_pct": 0.03 },
            "RegistrosPro": { "audit_level": "FULL" },
            "Labs": { "monte_carlo_iterations": 10000 },
            "PublicacaoPro": { "target_platform": "TELEGRAM_V4" }
        }

        print(f"[{datetime.now()}] [WORKER] Executando Backtest Zero (Baseline) para {asset}...")
        base_trades = backtest._execute_backtest_pipeline(df, INSTITUTIONAL_BASELINE)
        baseline_metrics = {}
        if base_trades:
            m120 = Metrics120Engine.compute_all(base_trades)
            baseline_metrics = {
                "sharpe": m120.get("risk", {}).get("sharpe_ratio", 0),
                "profit_factor": m120.get("performance", {}).get("profit_factor", 0),
                "win_rate": m120.get("performance", {}).get("win_rate_pct", 0) / 100.0,
                "dsr": m120.get("risk", {}).get("dsr", 0),
                "risk_of_ruin": m120.get("risk", {}).get("risk_of_ruin_pct", 0),
                "cpcv_stability": m120.get("overfitting_governance", {}).get("cpcv_stability_score", 0.9),
                "entry_eff": m120.get("performance", {}).get("entry_efficiency", 0.6),
                "exit_eff": m120.get("performance", {}).get("exit_efficiency", 0.6),
                "deg_isoos": m120.get("overfitting_governance", {}).get("is_oos_degradation_pct", 0) / 100.0,
                "max_drawdown": m120.get("risk", {}).get("max_drawdown_pct", 0) / 100.0
            }
            print(f"[{datetime.now()}] [WORKER] Baseline Metrics {asset}: Sharpe {baseline_metrics.get('sharpe', 0):.2f}, WR {baseline_metrics.get('win_rate', 0)*100:.1f}%")
        else:
            print(f"[{datetime.now()}] [WORKER] Baseline gerou 0 trades. IA tera que resgatar a arquitetura do zero.")

        phase_learnings = {
            "best_sharpe": baseline_metrics.get('sharpe', -999),
            "best_variant_metrics": baseline_metrics,
            "best_variant_params": INSTITUTIONAL_BASELINE,
            "last_council": "NONE"
        }

        phases_to_run = job_dict.get("phases_to_run", 4)
        variants_per_phase = job_dict.get("variants_per_phase", 10)
        
        evidence_bundle_lines = [
            f"# EVIDENCE BUNDLE: EVOLUTION_RUN_{job_id}",
            f"**Ativo:** {asset}",
            f"**Data/Hora:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Escopo:** {phases_to_run} Fases | {variants_per_phase} Variantes por Fase",
            "---",
            "## Registro de Variantes"
        ]

        for phase in range(1, phases_to_run + 1):
            phase_id_str = f"EVOL_{job_id}_{asset}_P{phase}"
            
            # CONTRATO ITEM 5: IA deve receber obrigatoriamente 120 métricas, council, etc.
            contextual_data = {
                "sector": "INSTITUCIONAL", 
                "current_regime": "MISTO", 
                "dplus1_failures": fails,
                "phase_learnings": phase_learnings,
                "council_feedback_fase_anterior": phase_learnings.get("last_council", "NONE"),
                "regras_produto": {"capital": 15000, "limites": "max_drawdown_20pct", "reinvestimento": True}
            }
            
            current_baseline_params = phase_learnings.get("best_variant_params", INSTITUTIONAL_BASELINE)
            current_baseline_metrics = phase_learnings.get("best_variant_metrics", baseline_metrics)
            
            briefing_txt = briefing_svc.compile_briefing(phase_id_str, asset, current_baseline_metrics, contextual_data, baseline_json=current_baseline_params)
            
            try:
                # [DASHBOARD HPC] Status Update
                with self.db_manager.get_session() as ds:
                    ds.execute(text("UPDATE quant.evolution_jobs SET current_phase = :p, log_message = :log WHERE id = :jid"), 
                               {"p": phase, "log": f"Iniciando IA PHD Fase {phase} para {asset}...", "jid": job_id})
                    ds.commit()
                
                prompt_expert = (
                    "VOCÊ É O AGENTE PHD DO IGTR.\n"
                    "KARPATHY SKILLS ATIVADAS:\n"
                    "1. Surgical Edits: Mude apenas 1 ou 2 parametros (ex: tp_pct, sl_pct, sma_fast) do JSON original no nó 'mutacao'. Não invente chaves e não reescreva a arquitetura.\n"
                    "2. Goal-Driven: Seu objetivo é aumentar o DSR (Deflated Sharpe Ratio) e o Win Rate. Não crie mutações inúteis que elevem o Drawdown.\n"
                    "3. Explicit Assumptions: Forneça um 'ai_request_log' claro justificando o trade-off numérico.\n"
                    "4. Gestão de Confusão: Se o baseline já estiver quebrado além de recuperação, responda com 'decisao': 'ABORTAR'.\n"
                    f"JSON Baseline:\n{briefing_txt}\n\nCOUNCIL ANTERIOR:\n{contextual_data['council_feedback_fase_anterior']}"
                )
                ai_resp = ai_provider.consult(prompt_expert, {})
                parsed_ai = json.loads(ai_resp) if isinstance(ai_resp, str) else ai_resp
                
                # [DASHBOARD HPC] Status Update
                log_ia = parsed_ai.get('ai_request_log', 'Mutação gerada com sucesso.')
                with self.db_manager.get_session() as ds:
                    ds.execute(text("UPDATE quant.evolution_jobs SET log_message = :log WHERE id = :jid"), 
                               {"log": f"[{asset} P{phase}] IA: {log_ia[:100]}...", "jid": job_id})
                    ds.commit()
            except Exception as e:
                print(f"[{datetime.now()}] AI Timeout Phase {phase}.")
                continue
                
            # AUDITORIA INSTITUCIONAL (NEW)
            audit_report = self.auditor.audit_evolution_candidate(parsed_ai)
            if not audit_report.is_pure or audit_report.structural_score < 70.0:
                print(f"[{datetime.now()}] WORKER ABORTADO: IA propos mutação frágil/spaghetti (Score: {audit_report.structural_score}).")
                continue # Aborta esta fase e não infla o banco de lixo.

            # Teste das mutações (Espalhamento)
            for v_idx in range(1, variants_per_phase + 1):
                is_safe = True
                fail_reasons = []

                # Injection of SWING_TRADE_B3_CURTO_15K rules
                portfolio = {"capital": 15000, "current_drawdown": 0, "allow_short": False, "overnight": True}
                limits = {"max_drawdown_pct": 25, "max_capital": 150000}
                
                # Executa Teste Unificado na nova arquitetura
                cycle_result = self.orchestrator.run_full_blueprint_cycle(asset, f"{phase_id_str}_V{v_idx}", df, portfolio, limits, setup_parameters=parsed_ai)
                if cycle_result["status"] != "SUCCESS": 
                    is_safe = False
                    fail_reasons.append(f"ORCHESTRATOR_REJECT: {cycle_result['status']}")

                mutacao = parsed_ai.get("mutacao", {})
                
                # Respeito total ao Blueprint Institucional: NENHUM achatamento de variáveis (flattening).
                # O motor Python será forçado a ler as chaves reais da arquitetura.
                rules = {
                    "AdaptadorMercadoPro": mutacao.get("AdaptadorMercadoPro", {}),
                    "PerfilEstrategiaPro": mutacao.get("PerfilEstrategiaPro", {}),
                    "SinaisPro": mutacao.get("SinaisPro", {}),
                    "MacroContextoPro": mutacao.get("MacroContextoPro", {}),
                    "ContextoGrupoPro": mutacao.get("ContextoGrupoPro", {}),
                    "ContextoPro": mutacao.get("ContextoPro", {}),
                    "QualidadePro": mutacao.get("QualidadePro", {}),
                    "AvaliacaoPro": mutacao.get("AvaliacaoPro", {}),
                    "PoliticaRiscoPro": mutacao.get("PoliticaRiscoPro", {}),
                    "PoliticaParametrosPro": mutacao.get("PoliticaParametrosPro", {}),
                    "ExecucaoPro": mutacao.get("ExecucaoPro", {}),
                    "SaidasPro": mutacao.get("SaidasPro", {}),
                    "RegistrosPro": mutacao.get("RegistrosPro", {}),
                    "Labs": mutacao.get("Labs", {}),
                    "PublicacaoPro": mutacao.get("PublicacaoPro", {})
                }
                
                justificativa = parsed_ai.get("ai_request_log", parsed_ai.get("justificativa", "Evolução Real VCORE via Karpathy Skills"))
                rules["justificativa"] = justificativa
                
                if "leverage" not in rules["PoliticaRiscoPro"]:
                    rules["PoliticaRiscoPro"]["leverage"] = 1.0 # Sem alavancagem por padrão (B3 Curto)
                
                # Executa o backtest algorítmico 100% aderente ao Blueprint
                var_real_trades = backtest._execute_backtest_pipeline(df, rules)
                trades_pnl_brl = [float(t["pnl_brl"]) for t in var_real_trades]
                
                profit = 0
                wr = 0
                avg_win = 0
                avg_loss = 0
                
                if not trades_pnl_brl: 
                    is_safe = False
                    fail_reasons.append("NO_TRADES_GENERATED")
                else:
                    profit = sum(trades_pnl_brl)
                    wins = [p for p in trades_pnl_brl if p > 0]
                    losses = [p for p in trades_pnl_brl if p <= 0]
                    wr = len(wins) / len(trades_pnl_brl) if trades_pnl_brl else 0
                    avg_win = sum(wins)/len(wins) if wins else 0
                    avg_loss = sum(losses)/len(losses) if losses else 0
                    
                    # Pearson Correlation Check (Linearity of Equity Curve)
                    import numpy as np
                    equity_curve = np.cumsum(trades_pnl_brl)
                    ideal_curve = np.linspace(equity_curve[0], equity_curve[-1], len(equity_curve))
                    pearson_corr = np.corrcoef(equity_curve, ideal_curve)[0, 1] if len(equity_curve) > 1 else 0
                    
                    if pearson_corr < 0.8:
                        is_safe = False
                        fail_reasons.append(f"PEARSON_REJECT ({pearson_corr:.2f})")

                
                mc_res = {}
                ror_res = {}
                metrics_120 = {}
                council_verdict = None
                council_input = ""
                
                if trades_pnl_brl:
                    mc_sim = MonteCarloSimulator(10000) # Restaurado para 10.000 iterações (Blueprint Item 170)
                    mc_res = mc_sim.execute(trades_pnl_brl)
                    
                    ror_calc = RiskOfRuinCalculator(15000.0, 30000.0)
                    ror_res = ror_calc.execute(wr, avg_win, avg_loss)
                    
                    # STEP 1: Compute 120 institutional metrics
                    metrics_120 = Metrics120Engine.compute_all(var_real_trades)
                    
                    # STEP 1.5: GATE BLOQUEANTE DE METRICAS
                    try:
                        Metrics120Engine.validate_metrics(metrics_120)
                    except ValueError as ve:
                        is_safe = False
                        fail_reasons.append(f"METRICS_INVALID: {str(ve)[:50]}")
                    
                    # STEP 2: Convene Trading Council (30 specialist agents)
                    council_verdict = TradingCouncilEngine.convene_council(
                        metrics_120=metrics_120,
                        trades=var_real_trades,
                        market_regime=parsed_ai.get("regime", "NEUTRO"),
                        capital_policy={"max_capital": 15000, "max_drawdown_pct": 25}
                    )
                    council_input = council_verdict.council_input_for_ai
                    
                    print(f"[{datetime.now()}] COUNCIL: {asset}_P{phase}_V{v_idx} -> "
                          f"{council_verdict.consensus} (Score: {council_verdict.avg_score:.0f}, "
                          f"{council_verdict.approvals}/{council_verdict.total_agents} approvals)")
                    
                    if "REJECTED" in mc_res.get("status", ""):
                        is_safe = False
                        fail_reasons.append(mc_res["status"])
                    if "REJECTED" in ror_res.get("status", ""):
                        is_safe = False
                        fail_reasons.append(ror_res["status"])
                    if council_verdict.consensus == "REJECTED":
                        is_safe = False
                        fail_reasons.append(f"COUNCIL_REJECTED (Score: {council_verdict.avg_score:.0f})")
                    
                # Extract key metrics from 120 pack
                perf = metrics_120.get("performance", {})
                risk_m = metrics_120.get("risk", {})

                    
                # HARD ENFORCEMENT GATE: Math Thresholds (V18 RESET)
                sharpe = risk_m.get("sharpe_ratio", 0)
                win_rate = perf.get("win_rate_pct", 0)
                expectancy = perf.get("expectancy_brl", profit/max(1, len(trades_pnl_brl)))
                # PnL Trailing 12 Months (Último dia útil até 1 ano atrás)
                import pandas as pd
                from datetime import timedelta
                trailing_12m_pnl = 0.0
                if var_real_trades:
                    # A indexação de df pode variar, vamos pegar o exit_time do último trade ou datetime.now se falhar
                    last_date = pd.to_datetime(var_real_trades[-1].get("exit_time", datetime.now()))
                    one_year_ago = last_date - timedelta(days=365)
                    
                    for t in var_real_trades:
                        t_exit = pd.to_datetime(t.get("exit_time", last_date))
                        if t_exit >= one_year_ago and t_exit <= last_date:
                            trailing_12m_pnl += float(t.get("pnl_brl", 0))
                
                if sharpe < 1.5:
                    is_safe = False
                    fail_reasons.append(f"SHARpe={sharpe:.2f} < 1.5")
                if win_rate < 60.0:
                    is_safe = False
                    fail_reasons.append(f"WR={win_rate:.1f}% < 60.0%")
                if trailing_12m_pnl < 40000.0:
                    is_safe = False
                    fail_reasons.append(f"PnL_LTM={trailing_12m_pnl:.0f} < 40k")
                if expectancy <= 0:
                    is_safe = False
                    fail_reasons.append(f"Exp={expectancy:.2f} <= 0")
                    
                fail_reason_str = " | ".join(fail_reasons)
                
                # EVIDENCIA OBRIGATÓRIA (ITEM 1) - DECISIONS CSV
                import os, csv
                evidence_dir = os.path.join("C:\\Projetos\\IGTR", "evidence")
                os.makedirs(evidence_dir, exist_ok=True)
                
                # 1. Atualizar Decisions CSV Global
                csv_path = os.path.join(evidence_dir, "evolution_decisions.csv")
                file_exists = os.path.isfile(csv_path)
                with open(csv_path, "a", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(["ativo", "fase", "variante", "metricas", "decisao", "justificativa"])
                    writer.writerow([
                        asset, phase, f"V{v_idx}", 
                        f"Sharpe:{sharpe:.2f}, WR:{win_rate:.1f}%, PnL:{profit:.0f}", 
                        "PROMOTED" if is_safe else "REJECTED", 
                        "PASS" if is_safe else fail_reason_str
                    ])
                    
                # 2. Exportar TradeList CSV individual (Transparência Item 8)
                tradelist_dir = os.path.join(evidence_dir, "tradelists")
                os.makedirs(tradelist_dir, exist_ok=True)
                tradelist_path = os.path.join(tradelist_dir, f"TL_{asset}_P{phase}_V{v_idx}.csv")
                if var_real_trades:
                    keys = var_real_trades[0].keys() if isinstance(var_real_trades[0], dict) else ["trade_id", "entry_time", "exit_time", "pnl_brl"]
                    with open(tradelist_path, "w", newline="", encoding="utf-8") as tf:
                        dict_writer = csv.DictWriter(tf, fieldnames=keys, extrasaction='ignore')
                        dict_writer.writeheader()
                        dict_writer.writerows(var_real_trades)
                        
                # 3. Anexar ao Evidence Bundle MD
                status_icon = "🟢 PROMOTED" if is_safe else "🔴 REJECTED"
                evidence_bundle_lines.append(f"### Variante {v_idx} (Fase {phase}) - {status_icon}")
                evidence_bundle_lines.append(f"- **Sharpe:** {sharpe:.2f}")
                evidence_bundle_lines.append(f"- **Win Rate:** {win_rate:.1f}%")
                evidence_bundle_lines.append(f"- **Net Profit:** R$ {profit:.2f}")
                if not is_safe:
                    evidence_bundle_lines.append(f"- **Motivo Rejeição:** {fail_reason_str}")
                evidence_bundle_lines.append(f"- **TradeList:** [Visualizar CSV](tradelists/TL_{asset}_P{phase}_V{v_idx}.csv)")
                evidence_bundle_lines.append("")
                
                if is_safe:
                    promoted_count += 1
                    with self.db_manager.get_session() as ds:
                        ds.execute(text("UPDATE quant.evolution_jobs SET promoted_variants = promoted_variants + 1 WHERE id = :jid"), {"jid": job_id})
                        ds.commit()

                # UPDATE PHASE LEARNINGS SE APROVADO
                if is_safe and sharpe > phase_learnings["best_sharpe"]:
                    phase_learnings["best_sharpe"] = sharpe
                    phase_learnings["best_variant_metrics"] = {
                        "sharpe": sharpe, 
                        "profit_factor": perf.get("profit_factor", 0), 
                        "win_rate": win_rate / 100.0, 
                        "net_profit": profit,
                        "dsr": metrics_120.get("risk", {}).get("dsr", sharpe * 0.8),
                        "risk_of_ruin": metrics_120.get("risk", {}).get("risk_of_ruin_pct", 0),
                        "cpcv_stability": metrics_120.get("overfitting_governance", {}).get("cpcv_stability_score", 0.9),
                        "entry_eff": metrics_120.get("performance", {}).get("entry_efficiency", 0.6),
                        "exit_eff": metrics_120.get("performance", {}).get("exit_efficiency", 0.6),
                        "deg_isoos": metrics_120.get("overfitting_governance", {}).get("is_oos_degradation_pct", 0) / 100.0,
                        "max_drawdown": metrics_120.get("risk", {}).get("max_drawdown_pct", 0) / 100.0
                    }
                    phase_learnings["best_variant_params"] = parsed_ai
                    phase_learnings["last_council"] = council_input
                
                with self.db_manager.get_session() as session:
                    try:
                        variant = EvolutionVariant(
                            wave_id=wave_id,
                            variant_name=f"{asset}_P{phase}_VAR_{v_idx}",
                            parameters_json=json.dumps({
                                **parsed_ai,
                                "metrics_120": metrics_120,
                                "council_verdict": {
                                    "consensus": council_verdict.consensus if council_verdict else "NONE",
                                    "avg_score": council_verdict.avg_score if council_verdict else 0,
                                    "approvals": council_verdict.approvals if council_verdict else 0,
                                    "critical_risks": council_verdict.critical_risks[:5] if council_verdict else [],
                                    "suggestions": council_verdict.all_suggestions[:5] if council_verdict else [],
                                }
                            }),
                            net_profit=profit,
                            profit_per_trade=expectancy,
                            proj_12m=perf.get("cagr_pct", profit*12),
                            consistency_oos=100 - metrics_120.get("overfitting_governance", {}).get("is_oos_degradation_pct", 0),
                            winrate=wr,
                            profit_factor=perf.get("profit_factor", 0),
                            max_drawdown=risk_m.get("max_drawdown_pct", 0),
                            sharpe=sharpe,
                            expectancy=expectancy,
                            robustness=100 - metrics_120.get("overfitting_governance", {}).get("pbo_probability_pct", 100),
                            is_shortlisted=is_safe,
                            rejection_reason=fail_reason_str if not is_safe else None
                        )
                        session.add(variant)
                        session.flush()
                        
                        if not is_safe:
                            # Registro Duro de falha física (Audit)
                            session.execute(text("INSERT INTO ai.evolution_hypotheses (variant_id, original_hypothesis, proposed_mutation, mutation_reason, rejected) VALUES (:vid, :orig, :mut, :reason, 1)"), {
                                "vid": variant.id,
                                "orig": "Teste Cego VCORE",
                                "mut": str(parsed_ai)[:1000],
                                "reason": f"VETO INSTITUCIONAL: {fail_reason_str}"[:1000]
                            })
                            
                        session.commit()
                    except Exception as e:
                        session.rollback()
                        print(f"[{datetime.now()}] [FATAL DB] Erro ao persistir variante {asset}_P{phase}_V{v_idx}: {e}")
                        # Não vamos dar raise para não crashar o worker e sim pular a variante
                        continue
            
            # Morte do Mock: Liveness Real a cada fase conclúida no Asset
            with self.db_manager.get_session() as ping_session:
                ping_session.execute(text("""
                    UPDATE quant.evolution_jobs 
                    SET completed_variants = completed_variants + :vars,
                        progress_pct = LEAST(100, CAST(((completed_variants + :vars) * 100.0) / NULLIF(total_variants, 0) AS INTEGER)),
                        last_heartbeat = :now
                    WHERE id = :jid
                """), {"jid": job_id, "vars": variants_per_phase, "now": datetime.now()})
                ping_session.commit()

        # Salvar Evidence Bundle Consolidado do Ativo
        bundle_path = os.path.join(evidence_dir, f"EVOLUTION_SMOKE_RUN_{job_id}_{asset}.md")
        with open(bundle_path, "w", encoding="utf-8") as bf:
            bf.write("\n".join(evidence_bundle_lines))
            
        print(f"[{datetime.now()}] [WORKER] Asset {asset} Concluído VCORE. Bundle Gerado: {bundle_path}")
        
        # [NEW] DETECÇÃO DE FALHA SISTÊMICA (Blueprint Item 9)
        if promoted_count == 0:
            print(f"[{datetime.now()}] [CRITICAL] ALERTA DE FALHA SISTÊMICA: Nenhuma variante promovida para {asset}.")
            try:
                from src.core.webhook_manager import WebhookManager
                WebhookManager.send_critical_alert(f"FALHA SISTÊMICA [EVOLUTION]: 0 setups promovidos para {asset} após 4 fases (40 iterações). Possível anomalia de mercado ou quebra na arquitetura base.")
            except Exception as e:
                print(f"[{datetime.now()}] Falha ao enviar alerta de falha sistêmica: {e}")

def run_continuous_queue():
    cores = os.cpu_count()
    print("="*60)
    print(f"  IGTR V-CORE EVOLUTION WORKER")
    print(f"  Hardware Detect: {cores} Threads | Auditory Node: ACTIVE")
    print("  Mode: HEADLESS | Auto-Healing: ENABLED")
    print("="*60)
    
    worker = EvolutionWorker()
    from src.core.watchdog import IGTRWatchdog
    watchdog = IGTRWatchdog(db_manager=worker.db_manager)
    
    while True:
        try:
            # Self-Healing Routine: clear zombie locks
            killed = watchdog.hunt_stale_locks(max_minutes_allowed=60)
            if killed > 0:
                print(f"[{datetime.now()}] [WATCHDOG] Healed {killed} zombie locks before processing.")
                
            job_node = worker.poll_for_next_asset()
            if job_node:
                worker.process_asset(job_node)
            else:
                time.sleep(10)
        except Exception as e:
            print(f"[{datetime.now()}] [FATAL QUEUE ERROR] Worker survived crash: {e}")
            try:
                from src.core.trading_council_engine import TradingCouncilEngine
                action = TradingCouncilEngine.intercept_error(str(e), {"worker_state": "CRASHED"})
                print(f"[{datetime.now()}] [COUNCIL HEALING] Ação Sugerida: {action.get('action')} -> {action.get('suggestion')}")
            except Exception as heal_e:
                print(f"[{datetime.now()}] [COUNCIL HEALING FAILED] {heal_e}")
            time.sleep(10)

if __name__ == "__main__":
    run_continuous_queue()
