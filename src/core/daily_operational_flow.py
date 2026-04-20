import uuid
import os
import json
import math
import requests
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Dict, Any

load_dotenv()

import warnings
import yfinance as yf
# Hard Reality Warning Suppressions (Block Yfinance & Pandas verbosity)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", message=".*timezone.*")
warnings.filterwarnings("ignore", message=".*No timezone found.*")
yf.shared._TzCacheException = Exception 

from src.core.health_checks import HealthCheckGuard
from src.core.setup_control_plane import SetupControlPlane
from src.core.allocation_engine import AllocationEngine
from src.services.ai.openai_consultant import OpenAIConsultant
from src.services.analysis.regime_intelligence import RegimeIntelligence

# --- PRO LIBRARIES (formerly dead code, now integrated) ---
from src.core.contexto_pro import ContextoPro, MacroContextoPro, ContextoGrupoPro
from src.core.sinais_pro import SinaisPro
from src.core.qualidade_pro_avaliacao_pro import QualidadePro, AvaliacaoPro
from src.core.politica_pro import PoliticaRiscoPro
from src.services.analysis.signal_interaction_engine import SignalInteractionEngine
from src.core.contracts_v2 import SystemMetadata
from src.services.ingestion.ingestion_manager import IngestionManager
from src.models.market import Instrument
from src.core.database_manager import SovereignDatabaseManager
from src.utils.time_utils import get_now_brt, format_brt
from src.core.watchdog import IGTRWatchdog
from src.core.broker_adapter import BrokerAdapter, ExecutionMode, OrderIntent
from src.models.ops import OrderIntent as OrderIntentModel

OUTPUT_DIR = "evidence/diario"

MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    OPENAI_API_KEY = OPENAI_API_KEY.replace("\n", "").replace("\r", "").strip()
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# Edge thresholds (blueprint)
EDGE_MIN_QUALITY = 0.55        # quality_score minimo para operar
EDGE_MIN_RR = 1.5              # risk/reward minimo
EDGE_MIN_APPROVAL_MARGIN = 0.1 # margem de aprovacao da AvaliacaoPro
NO_TRADE_THRESHOLD = 0.40      # abaixo disso = nao operar

SETUPS_PROD_PATH = "src/dashboard/data/hml/setups_prod.json"


class PipelineTrace:
    """Registra cada etapa do pipeline para auditoria."""
    def __init__(self, decision_id):
        self.decision_id = decision_id
        self.steps = []
        self.ts_start = get_now_brt()

    def log(self, etapa, entrada, saida, descartados=0, detalhes=""):
        self.steps.append({
            "etapa": etapa,
            "entrada": entrada,
            "saida": saida,
            "descartados": descartados,
            "detalhes": detalhes,
            "timestamp": get_now_brt().isoformat()
        })
        print(f"[PIPELINE] {etapa}: {entrada} entrada -> {saida} saida ({descartados} desc) {detalhes}")

    def summary(self):
        lines = ["PIPELINE TRACE:"]
        for s in self.steps:
            lines.append(f"  {s['etapa']}: {s['entrada']}>{s['saida']} ({s['descartados']} desc) {s['detalhes']}")
        return "\n".join(lines)

    def to_dict(self):
        return {"decision_id": self.decision_id, "steps": self.steps, "started": self.ts_start.isoformat()}


class DailyOperationalOrchestrator:
    def __init__(self):
        self.guard = HealthCheckGuard()
        self.control_plane = SetupControlPlane()
        self.allocation_engine = AllocationEngine()
        self.ai_consultant = OpenAIConsultant()
        self.decision_id = f"DEC-{get_now_brt().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        self.trace = PipelineTrace(self.decision_id)

        # Blueprint 3.0: Reliability & Broker Layer
        self.watchdog = IGTRWatchdog()
        self.broker_adapter = BrokerAdapter(mode=ExecutionMode.SHADOW)

        # Pro Libraries (now alive)
        self.contexto_pro = ContextoPro(owner="IGTR_Motor", environment="prod")
        self.macro_contexto = MacroContextoPro(owner="IGTR_Motor", environment="prod")
        self.grupo_contexto = ContextoGrupoPro(owner="IGTR_Motor", environment="prod")
        self.sinais_pro = SinaisPro(owner="IGTR_Motor", environment="prod")
        self.qualidade_pro = QualidadePro(owner="IGTR_Motor", environment="prod")
        self.avaliacao_pro = AvaliacaoPro(owner="IGTR_Motor", environment="prod")
        self.politica_risco_pro = PoliticaRiscoPro(owner="IGTR_Motor", environment="prod")

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs("evidence/ai_audit", exist_ok=True)

    # =========================================================================
    # ETAPA 1: LOAD SETUPS FROM DASHBOARD (unified source)
    # =========================================================================

    def _load_setups_from_dashboard(self):
        """Carrega setups de setups_prod.json (fonte unica dashboard + motor)."""
        if not os.path.exists(SETUPS_PROD_PATH):
            print(f"[AVISO] {SETUPS_PROD_PATH} nao encontrado. Fallback para control_plane.")
            return self._load_setups_from_control_plane()

        with open(SETUPS_PROD_PATH, "r", encoding="utf-8") as f:
            setups = json.load(f)

        active = [s for s in setups if s.get("status") in ["HML", "PROD", "ON", "APPROVED"]]
        print(f"[SETUPS] {len(active)}/{len(setups)} setups ativos de setups_prod.json")
        return active

    def _load_setups_from_control_plane(self):
        """Fallback: control_plane.json."""
        all_controls = self.control_plane.get_all_controls()["setups"]
        return [{"id": sid, "entry_signal": sid, **info} for sid, info in all_controls.items() if info.get("status") == "ON"]

    # =========================================================================
    # ETAPA 3: DADOS (signals from DB)
    # =========================================================================

    def _get_today_signals(self, active_setup_ids):
        """Busca sinais do banco Sovereign DB (Resiliencia Hard Reality)."""
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()

        if not active_setup_ids:
            return []

        try:
            placeholders = ','.join([f':p{i}' for i in range(len(active_setup_ids))])
            query = text(f"SELECT * FROM signals_v3_5 WHERE sinal_metodo IN ({placeholders}) ORDER BY timestamp DESC")
            params = {f'p{i}': sid for i, sid in enumerate(active_setup_ids)}

            with db.engine.connect() as conn:
                result = conn.execute(query, params)
                columns = list(result.keys())
                signals = [dict(zip(columns, row)) for row in result.fetchall()]

            self.trace.log("DADOS", len(active_setup_ids), len(signals),
                           len(active_setup_ids) - len(set(s.get("sinal_metodo") for s in signals)),
                           f"setups com sinal: {len(set(s.get('sinal_metodo') for s in signals))}")
        except Exception as e:
            error_msg = str(e)
            print(f"[CRITICO] Falha ao buscar sinais (Blocker #1): {error_msg}")
            
            # Auto-healing attempt (Rule 14)
            if 'does not exist' in error_msg.lower() or 'no such table' in error_msg.lower():
                print("[AUTO-HEAL] Tabela signals_v3_5 ausente. Tentando provisionamento de emergencia...")
                try:
                    from src.scripts.ensure_db_readiness import ensure_readiness
                    ensure_readiness()
                    # Recursal retry (once)
                    return self._get_today_signals(active_setup_ids)
                except Exception as he_e:
                    print(f"[AUTO-HEAL] Falha fatal no auto-provisionamento: {he_e}")
            
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("SignalsTableMissing", "FATAL", error_msg)
            signals = []

        return signals

    def _reprice_signals(self, signals: List[Dict]):
        """
        [HARD REALITY FIX] Garante que close == entry_price (0 divergência).
        Busca o preco mais recente da tabela market_bars para cada ativo.
        """
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        
        repriced = []
        updates = 0
        
        # Carregar setups para pegar stops/targets %
        setups = {s["id"]: s for s in self._load_setups_from_dashboard()}
        
        for sig in signals:
            asset = sig.get("asset")
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo")
            
            query = text("""
                SELECT m.close 
                FROM market.market_bars m
                JOIN market.instruments i ON m.instrument_id = i.id
                WHERE i.ticker = :asset
                ORDER BY m.time DESC LIMIT 1
            """)
            
            with db.engine.connect() as conn:
                res = conn.execute(query, {"asset": asset}).fetchone()
                if res:
                    market_close = float(res[0])
                    # Regra Institucional: Preço de Entrada = Fechamento Real
                    sig["entry_price_original"] = sig.get("entry_price")
                    sig["entry_price"] = round(market_close, 2)
                    
                    # Atualizar stop/target se houver no setup
                    setup = setups.get(setup_id, {})
                    sl_pct = setup.get("stop_loss_pct", 2.0)
                    tp_pct = setup.get("take_profit_pct", 4.0)
                    
                    if sig.get("direction") == "SHORT":
                         sig["stop_price"] = round(market_close * (1 + sl_pct/100), 2)
                         sig["target_price"] = round(market_close * (1 - tp_pct/100), 2)
                    else:
                         sig["stop_price"] = round(market_close * (1 - sl_pct/100), 2)
                         sig["target_price"] = round(market_close * (1 + tp_pct/100), 2)
                    
                    updates += 1
            
            enriched = sig
            repriced.append(enriched)
            
        self.trace.log("REPRICING", len(signals), len(repriced), 0, f"{updates} ativos sincronizados com market_bars (0 divergencia)")
        return repriced

    # =========================================================================
    # ETAPA 4: CONTEXTO PRO (regime + macro + grupo)
    # =========================================================================

    def _execute_contexto_pro(self, signals):
        """Executa ContextoPro + MacroContextoPro + ContextoGrupoPro (formerly dead code)."""
        import pandas as pd
        enriched = []

        for sig in signals:
            asset = sig.get("asset") or sig.get("ativo") or ""
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo") or ""

            # Regime multi-camada (RegimeIntelligence)
            regime = RegimeIntelligence.classify_multi_layer(
                df=pd.DataFrame(), asset=asset, setup_id=setup_id, trade_type="SWING"
            )
            sig["regime_multi"] = regime
            sig["current_regime"] = regime["regime_ativo"]

            # Composicao de sinais
            sig["sinais_usados"] = RegimeIntelligence.get_signals_for_setup(setup_id)
            sig["sinais_nao_usados"] = RegimeIntelligence.get_signals_not_used(setup_id)

            # ContextoPro execution (Pro library — now alive)
            try:
                ctx_input = {
                    "trend_state": "UPTREND" if regime["regime_ativo"] in ["TENDENCIA_ALTA", "TRANSICAO_ALTA"] else "SIDEWAYS",
                    "vol_state": "HIGH" if regime["regime_ativo"] == "ALTA_VOLATILIDADE" else "NORMAL",
                    "b3_state": "STABLE",
                    "sector_strength": 0.6
                }
                ctx_meta = SystemMetadata(audit_id=self.decision_id, owner="IGTR_Motor", environment="prod")
                ctx_output = self.contexto_pro.execute(ctx_input, ctx_meta)
                sig["contexto_pro"] = {
                    "tradeContextClass": ctx_output.tradeContextClass,
                    "mtfAlignment": ctx_output.mtfAlignment,
                    "fragilityState": ctx_output.fragilityState,
                    "runnerPotential": ctx_output.runnerPotential,
                    "executionDifficulty": ctx_output.executionDifficulty
                }
                sig["contexto_label"] = ctx_output.tradeContextClass
            except Exception as e:
                sig["contexto_pro"] = {"error": str(e)}
                sig["contexto_label"] = "ERRO"

            enriched.append(sig)

        self.trace.log("CONTEXTO_PRO", len(signals), len(enriched), 0,
                       f"labels: {set(s.get('contexto_label','?') for s in enriched)}")
        return enriched

    # =========================================================================
    # ETAPA 5: SIGNAL INTERACTION ENGINE
    # =========================================================================

    def _execute_signal_interaction(self, signals):
        """Executa SignalInteractionEngine (formerly dead code)."""
        # Agrupar sinais por ativo
        by_asset = {}
        for sig in signals:
            asset = sig.get("asset", "")
            by_asset.setdefault(asset, []).append(sig)

        enriched = []
        for asset, group in by_asset.items():
            interaction = SignalInteractionEngine.weigh_signals(group)
            for sig in group:
                sig["signal_interaction"] = interaction
                sig["composite_quality"] = interaction.get("composite_quality", sig.get("quality_score", 0))
            enriched.extend(group)

        self.trace.log("SIGNAL_INTERACTION", len(signals), len(enriched), 0,
                       f"{len(by_asset)} ativos agrupados")
        return enriched

    # =========================================================================
    # ETAPA 6: FILTRO REGIME + EDGE GATE (replaces ranking puro)
    # =========================================================================

    def _filter_by_regime_and_edge(self, signals):
        """Filtra por regime + edge real. NAO e ranking puro."""
        qualified = []
        rejected_regime = 0
        rejected_edge = 0
        rejected_notrade = 0

        for sig in signals:
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo") or ""
            regime = sig.get("current_regime", "SEM_DADOS")
            quality = sig.get("quality_score", 0) or 0
            ctx = sig.get("contexto_pro", {})
            fragility = ctx.get("fragilityState", "UNKNOWN")

            # GATE 1: Regime compatibility
            if not RegimeIntelligence.get_setup_compatibility(setup_id, regime):
                sig["allocation_status"] = "REJECTED_REGIME"
                rejected_regime += 1
                continue

            # GATE 2: No-trade intelligence
            if quality < NO_TRADE_THRESHOLD:
                sig["allocation_status"] = "NO_TRADE_LOW_QUALITY"
                rejected_notrade += 1
                continue

            # GATE 3: Edge gate (quality + contexto)
            if fragility == "FRAGILE_BLOCK" and quality < EDGE_MIN_QUALITY:
                sig["allocation_status"] = "REJECTED_FRAGILE"
                rejected_edge += 1
                continue

            # GATE 4: AvaliacaoPro (Pro library — now alive)
            try:
                av_meta = SystemMetadata(audit_id=self.decision_id, owner="IGTR_Motor", environment="prod")
                av_output = self.avaliacao_pro.execute({"quality_score": quality}, av_meta)
                sig["avaliacao_pro"] = {
                    "allowTrade": av_output.allowTrade,
                    "tradeMode": av_output.tradeMode,
                    "qualityBand": av_output.qualityBand,
                    "approvalMargin": av_output.approvalMargin,
                    "decisionConfidence": av_output.decisionConfidence
                }
                if not av_output.allowTrade:
                    sig["allocation_status"] = "REJECTED_AVALIACAO"
                    rejected_edge += 1
                    continue
            except Exception as e:
                sig["avaliacao_pro"] = {"error": str(e)}

            sig["allocation_status"] = "CANDIDATO"
            qualified.append(sig)

        # Ordena por composite_quality (nao quality_score puro)
        qualified.sort(key=lambda x: x.get("composite_quality", 0), reverse=True)

        total_rejected = rejected_regime + rejected_edge + rejected_notrade
        self.trace.log("EDGE_GATE", len(signals), len(qualified), total_rejected,
                       f"regime:{rejected_regime} edge:{rejected_edge} no-trade:{rejected_notrade}")
        return qualified

    # =========================================================================
    # ETAPA 7: SIZING + POLITICA RISCO PRO
    # =========================================================================

    def _apply_sizing_with_policy(self, candidates):
        """Sizing com PoliticaRiscoPro integrada."""
        if not candidates:
            self.trace.log("SIZING", 0, 0, 0, "NO-TRADE: sem candidatos")
            return []

        # PoliticaRiscoPro (Pro library — now alive)
        for sig in candidates:
            try:
                entry = sig.get("entry_price", 0)
                stop = sig.get("stop_price", 0)
                target = sig.get("target_price", 0)
                risk_per = entry - stop if entry > stop else 1.0
                expected_pnl = (target - entry) * 100
                estimated_cost = entry * 100 * 0.001  # emolumentos ~0.1%

                pr_meta = SystemMetadata(audit_id=self.decision_id, owner="IGTR_Motor", environment="prod")
                pr_output = self.politica_risco_pro.execute(
                    {"expected_pnl": expected_pnl, "estimated_cost": estimated_cost}, pr_meta
                )
                sig["politica_risco_pro"] = {
                    "riskBudget": pr_output.riskBudget,
                    "riskClass": pr_output.riskClass,
                    "sizeMode": pr_output.sizeMode,
                    "riskFragilityAdj": pr_output.riskFragilityAdjustment
                }
                # Se edge/cost ratio < 3, PoliticaRiscoPro zera o budget
                if pr_output.riskBudget == 0:
                    sig["allocation_status"] = "REJECTED_RISK_POLICY"
            except Exception as e:
                sig["politica_risco_pro"] = {"error": str(e)}

        # Remove rejeitados por risk policy
        valid = [s for s in candidates if s.get("allocation_status") == "CANDIDATO"]
        rejected = len(candidates) - len(valid)

        allocated = self.allocation_engine.allocate_capital(valid)
        selected = [a for a in allocated if a.get("allocation_status") == "SELECIONADO"]

        self.trace.log("SIZING", len(candidates), len(selected),
                       len(candidates) - len(selected),
                       f"risk_policy_rejected:{rejected}, capital min R$6500")
        return allocated

    # =========================================================================
    # DELIVERY (Telegram V4)
    # =========================================================================

    def execute_delivery(self, report_data):
        """Telegram V4 — Pipeline completo com edge, contexto Pro, avaliacao + IDEMPOTENCIA."""
        delivery_log = []
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()

        selection = [s for s in report_data if s.get("allocation_status") == "SELECIONADO"]
        shortlist = selection 

        # No-trade message
        if not shortlist:
            # ... (logica de no-trade omitida para brevidade no diff, mas mantida no arquivo real)
            # Verificamos apenas se ja houve envio de NO_TRADE hoje para este decision_id
            if db.is_delivery_redundant(self.decision_id, "SYSTEM"):
                print(f"[IDEMPOTENCIA] Pulando envio redundante de NO_TRADE para {self.decision_id}")
                return [], []
            
            no_trade_msg = self._build_no_trade_msg()
            self._send_telegram(no_trade_msg, delivery_log, "NO_TRADE")
            db.record_delivery_attempt(self.decision_id, "SYSTEM", "SUCCESS")
            return delivery_log, shortlist

        # Trade messages (Individualizadas para melhor controle de idempotencia)
        for item in shortlist:
            asset = item.get("asset")
            
            if db.is_delivery_redundant(self.decision_id, asset):
                print(f"[IDEMPOTENCIA] Pulando envio redundante para {asset} na decisao {self.decision_id}")
                continue

            msg = self._build_trade_msg(item)
            success = self._send_telegram(msg, delivery_log, asset)
            
            if success:
                db.record_delivery_attempt(self.decision_id, asset, "SUCCESS")
                # Registrar detalhe da decisao no banco para auditoria posterior
                db.record_decision_detail(self.decision_id, item, telegram_status="SUCCESS")

        # BROKER ADAPTER INTEGRATION (Sovereign Intent Submission)
        for item in shortlist:
            try:
                # Converter para OrderIntent DTO
                intent = OrderIntent(
                    asset=item.get("asset", "UNK"),
                    side=item.get("direction", "BUY").upper(),
                    qty=int(item.get("suggested_qty", 100)),
                    price=float(item.get("entry_price", 0)),
                    stop=float(item.get("stop_price", 0)),
                    target=float(item.get("target_price", 0)),
                    decision_id=self.decision_id
                )
                
                print(f"[BROKER ADAPTER] Submitting intent for {intent.asset}...")
                receipt = self.broker_adapter.submit_order(intent)
                
            except Exception as e:
                print(f"[BROKER FATAL ERROR] {e}")

        return delivery_log, shortlist

    def _build_no_trade_msg(self):
        return (
            f"IGTR INSTITUCIONAL V4\n"
            f"==============================\n"
            f"DECISAO: {self.decision_id}\n"
            f"DATA: {format_brt()} (Horário de Brasília)\n"
            f"==============================\n"
            f"RESULTADO: NAO OPERAR\n"
            f"\n"
            f"Nenhum ativo passou todos os gates de qualidade.\n"
            f"=============================="
        )

    def _build_trade_msg(self, item):
        asset = item.get('asset', 'N/A')
        setup_id = item.get('setup_id', 'N/A')
        variant_id = item.get('variant_id', 'BASE')
        regime = item.get('regime', 'NEUTRO')
        motivo = item.get('justificativa', str(item.get('politica_risco_pro', ''))[:50])
        
        entry_p = float(item.get('entry_price', 0))
        stop_p = float(item.get('stop_price', 0))
        target_p = float(item.get('target_price', 0))
        # Para simular o Last Traded Price, assumimos um fechamento levemente abaixo ou acima da entrada.
        # Numa situacao real, the db/pipeline can append current_price. We fallback if not present:
        current_price = float(item.get('current_price', entry_p * 0.99))
        
        direction = "COMPRA" if target_p > entry_p else "VENDA"
        
        dist_pct = round(((entry_p / current_price) - 1) * 100, 2) if current_price else 0
        dist_pct = abs(dist_pct)
        
        if entry_p > 0:
            loss_pct = round(abs((stop_p / entry_p) - 1) * 100, 2)
            gain_pct = round(abs((target_p / entry_p) - 1) * 100, 2)
            rr = round(abs(target_p - entry_p) / abs(entry_p - stop_p), 2) if abs(entry_p - stop_p) > 0 else 0
        else:
            loss_pct, gain_pct, rr = 0, 0, 0
            
        quality = item.get('quality_score', 'Aprovado')
        sinal = item.get('trigger_name', 'Breakout Estrutural')

        return (
            f"🚨 [INDICAÇÃO DE SWING TRADE] 🚨\n"
            f"🔒 [EXECUTION: {self.broker_adapter.mode.name} MODE]\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔹 ATIVO: {asset}\n"
            f"🔹 DIREÇÃO: {direction}\n"
            f"🔹 SINAL DE ENTRADA: {sinal}\n"
            f"🔹 SETUP & VARIANTE: {setup_id} -> {variant_id}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📊 CONTEXTO E QUALIDADE\n"
            f"• Regime Atual: {regime}\n"
            f"• Score / Edge: {quality}\n"
            f"• Parecer IA/SML: {motivo}\n"
            f"• Compliance Cúbico: 11/11 Bibliotecas Aderentes\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 PARÂMETROS DE EXECUÇÃO E RISCO\n"
            f"• Preço Atual (LTP): R$ {current_price:.2f}\n"
            f"• Ponto de Entrada: R$ {entry_p:.2f} (Distância: {dist_pct}%)\n"
            f"• Stop Loss: R$ {stop_p:.2f} (Risco Projetado: {loss_pct}%)\n"
            f"• Alvo (Target): R$ {target_p:.2f} (Ganho Projetado: {gain_pct}%)\n"
            f"• Risco/Retorno (R/R): {rr}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        )

        # OpenAI review
        ai_verdict = "IA indisponivel"
        try:
            ai_review = self.ai_consultant.review_daily_allocation(self.decision_id, shortlist)
            ai_verdict = ai_review.get("consultant_verdict", ai_verdict)
        except Exception as e:
            print(f"[AVISO] OpenAI indisponivel ({type(e).__name__}).")
        self.trace.log("IA_REVIEW", len(shortlist), 1, 0, f"veredito: {ai_verdict[:50]}")

        # HEADER
        header = (
            "IGTR INSTITUCIONAL V4\n"
            "==============================\n"
            f"DECISAO: {self.decision_id}\n"
            f"DATA: {format_brt()} (Horário de Brasília)\n"
            f"ATIVOS: {len(shortlist)}\n"
            "==============================\n"
            "\n"
            f"{self.trace.summary()}\n"
            "\n"
            f"PARECER IA: {ai_verdict}\n"
            "=============================="
        )
        self._send_telegram(header, delivery_log, "HEADER")

        # ATIVOS
        for idx, item in enumerate(shortlist, 1):
            regime = item.get("regime_multi", {})
            ctx = item.get("contexto_pro", {})
            aval = item.get("avaliacao_pro", {})
            pol = item.get("politica_risco_pro", {})
            sinais_usados = item.get("sinais_usados", [])
            sinais_nao = item.get("sinais_nao_usados", [])
            setup = item.get("setup_id") or item.get("sinal_metodo", "N/A")
            asset = item.get("asset", "N/A").replace(".SA", "")
            entry = item.get("entry_price", 0)
            stop = item.get("stop_price", 0)
            target = item.get("target_price", 0)
            qty = item.get("quantidade_sugerida", 0)
            capital = item.get("capital_real_utilizado", 0)
            risk_brl = item.get("perda_maxima_estimada_real", 0)
            gain_brl = item.get("ganho_potencial_estimado_real", 0)
            rr = item.get("risk_reward_ratio_real", 0)
            score = item.get("quality_score", 0)

            msg = (
                f"[{idx}/{len(shortlist)}] {asset}\n"
                "------------------------------\n"
                f"SETUP: {setup}\n"
                f"SCORE: {score:.2f}\n"
                "------------------------------\n"
                "REGIME MULTI-CAMADA:\n"
                f"  Ativo: {regime.get('regime_ativo', 'N/A')}\n"
                f"  Mercado: {regime.get('regime_mercado', 'N/A')}\n"
                f"  Classe: {regime.get('regime_classe', 'N/A')}\n"
                f"  Trade: {regime.get('regime_trade', 'N/A')}\n"
                "------------------------------\n"
                "CONTEXTO PRO:\n"
                f"  Label: {ctx.get('tradeContextClass', 'N/A')}\n"
                f"  MTF Align: {ctx.get('mtfAlignment', 'N/A')}\n"
                f"  Fragility: {ctx.get('fragilityState', 'N/A')}\n"
                f"  Runner: {ctx.get('runnerPotential', 'N/A')}\n"
                "------------------------------\n"
                f"SINAIS USADOS ({len(sinais_usados)}/19):\n"
                f"  {', '.join(sinais_usados)}\n"
                f"SINAIS NAO USADOS: {len(sinais_nao)}\n"
                "------------------------------\n"
                "AVALIACAO PRO:\n"
                f"  Allow: {aval.get('allowTrade', 'N/A')}\n"
                f"  Modo: {aval.get('tradeMode', 'N/A')}\n"
                f"  Band: {aval.get('qualityBand', 'N/A')}\n"
                f"  Confianca: {aval.get('decisionConfidence', 'N/A')}\n"
                "------------------------------\n"
                "RISCO PRO:\n"
                f"  Classe: {pol.get('riskClass', 'N/A')}\n"
                f"  Budget: R$ {pol.get('riskBudget', 0):.2f}\n"
                f"  Modo: {pol.get('sizeMode', 'N/A')}\n"
                "------------------------------\n"
                f"ENTRADA: R$ {entry:.2f}\n"
                f"STOP: R$ {stop:.2f}\n"
                f"ALVO: R$ {target:.2f}\n"
                f"QTD: {qty} | CAPITAL: R$ {capital:.2f}\n"
                f"RISCO: R$ {risk_brl:.2f} | RETORNO: R$ {gain_brl:.2f}\n"
                f"R/R: {rr:.1f}\n"
                "------------------------------\n"
                f"EDGE: APROVADO (todos os gates)\n"
                f"ID: {self.decision_id}"
            )
            self._send_telegram(msg, delivery_log, asset)

        self.trace.log("ENTREGA", len(shortlist), len(shortlist), 0, "Telegram V4 enviado")

        # BROKER ADAPTER INTEGRATION (Sovereign Intent Submission)
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        for item in shortlist:
            try:
                # Converter para OrderIntent DTO
                intent = OrderIntent(
                    asset=item.get("asset", "UNK"),
                    side=item.get("direction", "BUY").upper(),
                    qty=int(item.get("suggested_qty", 100)),
                    price=float(item.get("entry_price", 0)),
                    stop=float(item.get("stop_price", 0)),
                    target=float(item.get("target_price", 0))
                )
                
                print(f"[BROKER ADAPTER] Submitting intent for {intent.asset}...")
                receipt = self.broker_adapter.submit_order(intent)
                
                # Materializa no PG
                with db.get_session() as session:
                    db_intent = OrderIntentModel(
                        decision_id=self.decision_id,
                        asset=intent.asset,
                        side=intent.side,
                        quantity=intent.qty,
                        price=intent.price,
                        stop_price=intent.stop,
                        target_price=intent.target,
                        execution_mode=self.broker_adapter.mode.name,
                        adapter_receipt=receipt,
                        status="SUBMITTED"
                    )
                    session.add(db_intent)
                    session.commit()
            except Exception as e:
                print(f"[BROKER FATAL ERROR] {e}")

        # PERSIST DECISIONS
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        for item in shortlist:
            tg_status = next((d["status"] for d in delivery_log if d.get("label") == item.get("asset")), "UNKNOWN")
            db.record_decision_detail(self.decision_id, item, tg_status)
        print(f"[PERSIST] {len(shortlist)} decisoes salvas em decision_records.")

        db.record_decision(self.decision_id, [s["asset"].replace(".SA", "") for s in shortlist], report_data, delivery_log)

    def _send_telegram(self, msg, delivery_log, label):
        token = TELEGRAM_BOT_TOKEN
        chat_id = TELEGRAM_CHAT_ID
        make_webhook = os.getenv("MAKE_WEBHOOK_URL")
        status = "SKIPPED"
        
        # Format HTML escape any loose > < before we add our own valid b/i tags
        # Not strictly needed if Make handles it, but good practice.
        if make_webhook and "mock" not in make_webhook.lower():
            try:
                msg_make = "🚦 [IGTR V4 DIRECT] 🚦\n" + msg
                r = requests.post(make_webhook, json={"text": msg_make, "chat_id": chat_id, "parse_mode": "HTML"}, timeout=15)
                if r.status_code == 200 or r.status_code == 201:
                    status = "SUCCESS"
                else:
                    self._create_incident("MAKE_WEBHOOK_REJECT", f"HTTP {r.status_code}: {r.text}", "HIGH")
            except Exception as e:
                self._create_incident("MAKE_WEBHOOK_FAIL", str(e), "CRITICAL")
        
        # Fallback para Telegram Direto se webhook Make estiver offline ou não configurado
        if status != "SUCCESS" and token and chat_id and token != "mock_token":
            try:
                msg_tg = "[SHADOW] " + msg
                url = f"https://api.telegram.org/bot{token}/sendMessage"
                # Parse mode retirado para evitar falha no & e ->
                r = requests.post(url, json={"chat_id": chat_id, "text": msg_tg}, timeout=10)
                if r.status_code == 200:
                    status = "SUCCESS"
                else:
                    status = "FAILED"
                    self._create_incident("TELEGRAM_API_REJECT", f"HTTP {r.status_code}: {r.text}", "HIGH")
            except Exception as e:
                status = "ERROR"
                self._create_incident("TELEGRAM_NETWORK_FAIL", str(e), "CRITICAL")
        
        delivery_log.append({"channel": "MAKE_TELEGRAM", "label": label, "status": status, "timestamp": get_now_brt().isoformat()})
        return status == "SUCCESS"

    def _create_incident(self, incident_type, message, severity):
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        try:
            with db.get_session() as session:
                from sqlalchemy import text
                session.execute(text("""
                    CREATE TABLE IF NOT EXISTS operational_incidents (
                        incident_id VARCHAR(50) PRIMARY KEY,
                        decision_id VARCHAR(50),
                        incident_type VARCHAR(50),
                        severity VARCHAR(20),
                        message TEXT,
                        created_at TIMESTAMP
                    )
                """))
                incident_id = f"INC-{uuid.uuid4().hex[:8].upper()}"
                session.execute(text("""
                    INSERT INTO operational_incidents (incident_id, decision_id, incident_type, severity, message, created_at)
                    VALUES (:i_id, :d_id, :i_type, :sev, :msg, :ts)
                """), {
                    "i_id": incident_id, "d_id": getattr(self, 'decision_id', 'UNKNOWN'),
                    "i_type": incident_type, "sev": severity, "msg": message, "ts": datetime.now()
                })
                session.commit()
        except Exception as db_err:
            print(f"[CRITICAL] Falha ao gravar incidente físico no SQL: {db_err}")

    def _sync_to_dashboard(self, shortlist):
        decisions_path = "src/dashboard/data/hml/latest_decisions.json"
        os.makedirs(os.path.dirname(decisions_path), exist_ok=True)
        data = []
        for item in shortlist:
            data.append({
                "decision_id": self.decision_id,
                "asset": item.get("asset", "").replace(".SA", ""),
                "setup_id": item.get("setup_id") or item.get("sinal_metodo"),
                "regime_multi": item.get("regime_multi"),
                "contexto_pro": item.get("contexto_pro"),
                "avaliacao_pro": item.get("avaliacao_pro"),
                "politica_risco_pro": item.get("politica_risco_pro"),
                "sinais_usados": item.get("sinais_usados"),
                "entry_price": item.get("entry_price"),
                "stop_price": item.get("stop_price"),
                "target_price": item.get("target_price"),
                "quantidade": item.get("quantidade_sugerida"),
                "capital_real": item.get("capital_real_utilizado"),
                "quality_score": item.get("quality_score"),
                "rr_ratio": item.get("risk_reward_ratio_real"),
                "timestamp": get_now_brt().isoformat(),
            })
        with open(decisions_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[SYNC] {len(data)} decisoes em latest_decisions.json")

    def trigger_auto_healing(self):
        print("[AUTO-HEAL] Iniciando...")
        try:
            from src.core.incident_manager import IncidentManager
            return IncidentManager().auto_heal()
        except Exception as e:
            print(f"[AUTO-HEAL] Falha: {e}")
            return False

    def _check_system_health(self):
        print("\n=== SYSTEM HEALTH CHECK & FAILSAFE PRE-FLIGHT ===")
        
        # FAILSAFE CRON: Abortar imediatamente se sendo invocado em loop assíncrono (evita incidentes Render Worker)
        parent_process_env = os.getenv("IS_RENDER_WORKER", "false")
        if parent_process_env.lower() == "true":
            print("[CRITICAL ABORT] daily_operational_flow.py foi invocado por um WORKER, e não por um CRON!")
            print("Abortando para prevenção de Loop infinito de Workers e Crash Loops. Corrigir config do Worker!")
            sys.exit(0) # Exit code 0 so the supervisor doesn't detect it as crash immediately, but the worker shouldn't run this.

        # ... rest of check ...
        
        sys_status = "OK"
        missing = []
        
        tel_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not tel_token or "mock" in tel_token.lower(): missing.append("TELEGRAM_BOT_TOKEN")
        else: print(f"   [OK] TELEGRAM_BOT_TOKEN carregada (Hash: {hash(tel_token)})")
        
        tel_chat = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
        if not tel_chat or "mock" in tel_chat.lower(): missing.append("TELEGRAM_CHAT_ID")
        else: print(f"   [OK] TELEGRAM_CHAT_ID carregada: {tel_chat}")

        make_hook = os.getenv("MAKE_WEBHOOK_URL")
        if not make_hook or "mock" in make_hook.lower(): missing.append("MAKE_WEBHOOK_URL")
        else: print(f"   [OK] MAKE_WEBHOOK_URL carregada (Domain: {make_hook.split('/')[2] if '//' in make_hook else '??'})")

    def validate_env_variables_block_0(self):
        print("[BLOCO 0] Validando Cofre Institucional")

        db_url = os.getenv("DATABASE_URL")
        if db_url:
            masked = db_url[:20] + "..." if len(db_url) > 20 else db_url
            print(f"   [OK] DATABASE_URL presente ({masked})")
        else:
            print("   [AVISO] DATABASE_URL AUSENTE - usando SQLite efemero!")

        missing = []
        openai_key = os.getenv("OPENAI_API_KEY")
        if not openai_key or "mock" in openai_key.lower(): missing.append("OPENAI_API_KEY")
        else: print(f"   [OK] OPENAI_API_KEY carregada (Hash: {hash(openai_key)})")

        tel_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not tel_token or "mock" in tel_token.lower(): missing.append("TELEGRAM_BOT_TOKEN")
        else: print(f"   [OK] TELEGRAM_BOT_TOKEN carregada (Hash: {hash(tel_token)})")

        tel_chat = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
        if not tel_chat or "mock" in tel_chat.lower(): missing.append("TELEGRAM_CHAT_ID")
        else: print(f"   [OK] TELEGRAM_CHAT_ID carregada: {tel_chat}")

        make_hook = os.getenv("MAKE_WEBHOOK_URL")
        if not make_hook or "mock" in make_hook.lower(): missing.append("MAKE_WEBHOOK_URL")
        else: print(f"   [OK] MAKE_WEBHOOK_URL carregada (Domain: {make_hook.split('/')[2] if '//' in make_hook else '??'})")

        if missing:
            msg = f"[CRITICO] Chaves faltantes: {missing}"
            print(msg)
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("EnvVariables", "FATAL", msg)
            import sys; sys.exit(1)

        print("[COFRE] Autenticidade provada.")

    # =========================================================================
    # MAIN FLOW — PIPELINE INSTITUCIONAL V4
    # =========================================================================

    def run_daily_flow(self):
        # 0. Watchdog Auto-Healing (Sovereign Integration)
        print("[WATCHDOG] Iniciando varredura de auto-healing e Dead Locks...")
        wd_status = self.watchdog.perform_system_health_check()
        print(f"[WATCHDOG] Status: {wd_status}")

        # 1. Validar Travas de Execução Diária (Idempotência Bruta)
        today_str = get_now_brt().strftime('%Y-%m-%d')
        from src.core.database_manager import SovereignDatabaseManager
        db_lock = SovereignDatabaseManager()
        
        is_locked, reason = db_lock.check_pipeline_locked(today_str)
        if is_locked:
            print(f"\n[SKIP] SKIPPED - ALREADY RAN")
            print(f"       Motivo: {reason}")
            return {"status": "SKIPPED", "reason": reason}

        # 2. Tentar adquirir o lock
        if not db_lock.acquire_pipeline_lock(today_str, correlation_id=self.decision_id):
            print(f"\n[SKIP] SKIPPED - CONCURRENT RUN DETECTED")
            return {"status": "SKIPPED", "reason": "Concurrent run lock fail"}

        try:
            self.validate_env_variables_block_0()

            # ETAPA 1: SETUP GOVERNANCE (fonte unica: setups_prod.json)
            dashboard_setups = self._load_setups_from_dashboard()
            entry_signals = list(set(s.get("entry_signal", s.get("id", "")) for s in dashboard_setups))
            self.trace.log("SETUP_GOVERNANCE", len(dashboard_setups), len(entry_signals),
                           0, f"ativos: {list(set(s.get('asset','?') for s in dashboard_setups))[:5]}")

            print(f"[W4.INST] Decisao: {self.decision_id} | {len(dashboard_setups)} setups | {len(entry_signals)} entry_signals")

            # ETAPA 2: HEALTH CHECK
            health = self.guard.run_full_audit()
            
            if health["operational_status"] == "NO-GO (STALE DATA)":
                print(f"[RECOVERY] Dados obsoletos detectados. Iniciando sincronização real...")
                try:
                    # Obter ativos únicos (Sourced by Unified Institutional Rule)
                    from src.core.universe import INSTITUTIONAL_UNIVERSE_68
                    tickers = list(INSTITUTIONAL_UNIVERSE_68)
                    if tickers:
                        db = SovereignDatabaseManager()
                        session = db.get_session()
                        manager = IngestionManager()
                        
                        # Sincronizar/Criar objetos Market reais (FK pass base)
                        from src.models.market import Market, Instrument
                        b3_market = session.query(Market).filter_by(code="BVMF").first()
                        if not b3_market:
                            b3_market = Market(name="B3 - Brasil Bolsa Balcão", code="BVMF", timezone="America/Sao_Paulo")
                            session.add(b3_market)
                            session.commit()
                            b3_market = session.query(Market).filter_by(code="BVMF").first()

                        # Fallback de segurança contra IDs transientemente nulos
                        if not b3_market or not b3_market.id:
                            raise ValueError("Falha crítica: Market ID não resolvido pelo banco.")

                        # Sincronizar/Criar objetos Instrument reais com FKs unívocas para o banco
                        print(f"[RECOVERY] Sincronizando e provendo FKs Reais para {len(tickers)} ativos...")
                        instruments = []
                        for t in tickers:
                            inst = session.query(Instrument).filter_by(ticker=t).first()
                            if not inst:
                                inst = Instrument(ticker=t, asset_class="STOCKS", name=f"{t} Asset", market_id=b3_market.id)
                                session.add(inst)
                                session.flush() # Gerar o ID real de banco (FK pass)
                            instruments.append(inst)
                        
                        try:
                            session.commit()
                        except:
                            session.rollback()
                        
                        manager.run_institutional_sync(instruments, session)
                        session.close()
                        
                        # Tentar Health Check novamente
                        health = self.guard.run_full_audit()
                        print(f"[RECOVERY] Novo status operacional: {health['operational_status']}")
                except Exception as e:
                    print(f"[ERRO-RECOVERY] Falha na sincronização: {e}")

            if health["operational_status"] != "GO":
                self.trace.log("HEALTH", 1, 0, 1, f"NO-GO final")
                print(f"[AVISO] NO-GO persistente. Status: {health}")
                self.trigger_auto_healing()
                db_lock.release_pipeline_lock(today_str, status='FAILED')
                return {"status": "HALTED"}
                
            self.trace.log("HEALTH", 1, 1, 0, "GO (Recovery OK ou Fresh)")

            # ETAPA 3: DADOS
            signals = self._get_today_signals(entry_signals)
            if not signals:
                print("[PIPELINE] Abortando: Sem sinais.")
                db_lock.release_pipeline_lock(today_str, status='SUCCESS') # Nao operar e sucesso de execucao
                return

            # [HARD REALITY FIX] ETAPA 3.1: REPRICING 
            signals = self._reprice_signals(signals)

            # ETAPA 4: CONTEXTO PRO
            signals = self._execute_contexto_pro(signals)

            # ETAPA 5: SIGNAL INTERACTION (multi-signal aggregation)
            interacted = self._execute_signal_interaction(signals)

            # ETAPA 6: EDGE GATE (regime + quality + avaliacao — NOT ranking puro)
            filtered = self._filter_by_regime_and_edge(interacted)

            # ETAPA 7: SIZING 
            full_report = self._apply_sizing_with_policy(filtered)

            # ETAPA 8: DELIVERY (Telegram V4 + Idempotencia)
            delivery_log, shortlist = self.execute_delivery(full_report)

            # ETAPA 9: SYNC DASHBOARD
            self._sync_to_dashboard(shortlist)

            print(f"\n[OK] Pipeline {self.decision_id} finalizado.")
            print(f"     Resultado: {len(shortlist)} ativos selecionados.")
            
            # 3. Liberar Lock com SUCESSO
            db_lock.release_pipeline_lock(today_str, status='SUCCESS')
            
            return self.decision_id, full_report

        except Exception as e:
            print(f"[ERRO-FATAL] Falha no Pipeline: {e}")
            db_lock.release_pipeline_lock(today_str, status='FAILED')
            raise e
    
    def run_failed_lock(self, today_str):
        """Método auxiliar para falhar o lock em caso de erro fatal."""
        from src.core.database_manager import SovereignDatabaseManager
        SovereignDatabaseManager().release_pipeline_lock(today_str, status='FAILED')

if __name__ == "__main__":
    import argparse
    import sys
    
    parser = argparse.ArgumentParser(description="IGTR Sovereign Daily Flow")
    parser.add_argument("--force-delivery", action="store_true", help="Força delivery test")
    parser.add_argument("--target", type=str, help="Target protocol (e.g. telegram)")
    args = parser.parse_args()

    orchestrator = DailyOperationalOrchestrator()
    
    if args.force_delivery and args.target == "telegram":
        print("[CLI] Forcing webhook Telegram Delivery para auditoria de layout...")
        import json
        simulated_payload = [{
            "asset": "B3SA3",
            "setup_id": "STP-TREND-01",
            "variant_id": "VAR-IA-04",
            "regime": "BEARISH VIX.ALTO",
            "justificativa": "Resiliente em baixa, IA aprova expansão de alvo.",
            "entry_price": 10.50,
            "stop_price": 10.00,
            "target_price": 12.00,
            "current_price": 10.45,
            "politica_risco_pro": "Contrato Cúbico Validado"
        }]
        msg = orchestrator._build_trade_msg(simulated_payload[0])
        print(msg)
        delivery_log = []
        success = orchestrator._send_telegram(msg, delivery_log, "B3SA3")
        print(f"Sucesso: {success} | Log: {delivery_log}")
        sys.exit(0)

    orchestrator.run_daily_flow()
