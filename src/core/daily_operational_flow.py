import uuid
import os
import json
import math
import requests
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Dict, Any

# Load env variables safely (Universal Cloud Standard)
load_dotenv()

from src.core.health_checks import HealthCheckGuard
from src.core.setup_control_plane import SetupControlPlane
from src.core.allocation_engine import AllocationEngine
from src.services.ai.openai_consultant import OpenAIConsultant
from src.services.evolution.setup_evolution_engine import SetupEvolutionEngine
from src.services.analysis.regime_intelligence import RegimeIntelligence

# Constants
OUTPUT_DIR = "evidence/diario"

# Environment
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    OPENAI_API_KEY = OPENAI_API_KEY.replace("\n", "").replace("\r", "").strip()
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


class PipelineTrace:
    """Registra cada etapa do pipeline para auditoria."""
    def __init__(self, decision_id):
        self.decision_id = decision_id
        self.steps = []
        self.ts_start = datetime.now()
    
    def log(self, etapa, entrada, saida, descartados=0, detalhes=""):
        self.steps.append({
            "etapa": etapa,
            "entrada": entrada,
            "saida": saida,
            "descartados": descartados,
            "detalhes": detalhes,
            "timestamp": datetime.now().isoformat()
        })
        print(f"[PIPELINE] {etapa}: {entrada} entrada -> {saida} saida ({descartados} descartados) {detalhes}")
    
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
        self.evolution_engine = SetupEvolutionEngine()
        self.decision_id = f"DEC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        self.trace = PipelineTrace(self.decision_id)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs("evidence/ai_audit", exist_ok=True)

    def _get_today_signals(self, active_setup_ids):
        """Fetch signals from Sovereign DB."""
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
                          len(active_setup_ids) - len(signals), f"setups: {active_setup_ids[:5]}...")
        except Exception as e:
            print(f"[ERRO] Falha ao buscar sinais: {e}")
            signals = []
        
        return signals

    def _enrich_with_regime(self, signals):
        """Enriquece sinais com regime multi-camada."""
        import pandas as pd
        enriched = []
        for sig in signals:
            asset = sig.get("asset") or sig.get("ativo") or ""
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo") or ""
            
            # Regime multi-camada
            regime = RegimeIntelligence.classify_multi_layer(
                df=pd.DataFrame(), asset=asset, setup_id=setup_id, trade_type="SWING"
            )
            sig["regime_multi"] = regime
            sig["current_regime"] = regime["regime_ativo"]
            
            # Composicao de sinais
            sig["sinais_usados"] = RegimeIntelligence.get_signals_for_setup(setup_id)
            sig["sinais_nao_usados"] = RegimeIntelligence.get_signals_not_used(setup_id)
            
            enriched.append(sig)
        
        self.trace.log("REGIME", len(signals), len(enriched), 0, 
                       f"regime: {enriched[0]['regime_multi']['resumo'] if enriched else 'N/A'}")
        return enriched

    def _filter_by_regime(self, signals):
        """Filtra sinais por compatibilidade de regime."""
        qualified = []
        rejected = 0
        for sig in signals:
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo") or ""
            regime = sig.get("current_regime", "SEM_DADOS")
            if RegimeIntelligence.get_setup_compatibility(setup_id, regime):
                sig["allocation_status"] = "CANDIDATO"
                qualified.append(sig)
            else:
                sig["allocation_status"] = "REJECTED_REGIME"
                rejected += 1
        
        qualified.sort(key=lambda x: x.get("quality_score", 0), reverse=True)
        self.trace.log("FILTRO_REGIME", len(signals), len(qualified), rejected)
        return qualified

    def _apply_sizing(self, candidates):
        """Sizing institucional com min R$ 6.500."""
        allocated = self.allocation_engine.allocate_capital(candidates)
        selected = [a for a in allocated if a.get("allocation_status") == "SELECIONADO"]
        rejected = len(candidates) - len(selected)
        self.trace.log("SIZING", len(candidates), len(selected), rejected, 
                       f"capital min R$6500, max 3 ativos")
        return allocated

    def execute_delivery(self, report_data):
        """Telegram V3 — Institucional com regime multi-camada + sinais + pipeline."""
        delivery_log = []
        
        selection = [s for s in report_data if s.get("allocation_status") == "SELECIONADO"]
        shortlist = selection[:3]
        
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
            "IGTR INSTITUCIONAL V3\n"
            "==============================\n"
            f"DECISAO: {self.decision_id}\n"
            f"DATA: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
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
            sinais_usados = item.get("sinais_usados", [])
            sinais_nao = item.get("sinais_nao_usados", [])
            setup = item.get("setup_id") or item.get("sinal_metodo", "N/A")
            asset = item.get("asset", "N/A")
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
                f"SINAIS USADOS ({len(sinais_usados)}/19):\n"
                f"  {', '.join(sinais_usados)}\n"
                f"SINAIS NAO USADOS: {len(sinais_nao)}\n"
                "------------------------------\n"
                f"ENTRADA: R$ {entry:.2f}\n"
                f"STOP: R$ {stop:.2f}\n"
                f"ALVO: R$ {target:.2f}\n"
                "------------------------------\n"
                f"QTD: {qty} acoes\n"
                f"CAPITAL: R$ {capital:.2f}\n"
                f"RISCO: R$ {risk_brl:.2f}\n"
                f"RETORNO: R$ {gain_brl:.2f}\n"
                f"R/R: {rr:.1f}\n"
                "------------------------------\n"
                f"ID: {self.decision_id}"
            )
            self._send_telegram(msg, delivery_log, asset)
        
        self.trace.log("ENTREGA", len(shortlist), len(shortlist), 0, "Telegram enviado")
        
        # PERSIST DECISIONS
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        for item in shortlist:
            tg_status = next((d["status"] for d in delivery_log if d.get("label") == item.get("asset")), "UNKNOWN")
            db.record_decision_detail(self.decision_id, item, tg_status)
        print(f"[PERSIST] {len(shortlist)} decisoes salvas em decision_records.")
        
        db.record_decision(self.decision_id, [s["asset"] for s in shortlist], report_data, delivery_log)
        
        # PERSIST PIPELINE TRACE
        trace_path = os.path.join(OUTPUT_DIR, f"pipeline_trace_{self.decision_id}.json")
        with open(trace_path, "w", encoding="utf-8") as f:
            json.dump(self.trace.to_dict(), f, indent=4, ensure_ascii=False)
        
        return delivery_log, shortlist

    def _send_telegram(self, msg, delivery_log, label):
        """Envia mensagem via Telegram API."""
        token = TELEGRAM_BOT_TOKEN
        chat_id = TELEGRAM_CHAT_ID
        status = "PENDING"
        if token and chat_id:
            try:
                url = f"https://api.telegram.org/bot{token}/sendMessage"
                resp = requests.post(url, json={"chat_id": chat_id, "text": msg}, timeout=10)
                status = "SUCCESS" if resp.status_code == 200 else f"FAILED_{resp.status_code}"
            except Exception as e:
                status = f"ERROR_{str(e)}"
        else:
            status = "SKIPPED"
        delivery_log.append({"channel": "TELEGRAM", "label": label, "status": status, "timestamp": datetime.now().isoformat()})

    def _sync_to_dashboard(self, shortlist):
        """Sincroniza decisoes com o dashboard."""
        decisions_path = "src/dashboard/data/hml/latest_decisions.json"
        os.makedirs(os.path.dirname(decisions_path), exist_ok=True)
        data = []
        for item in shortlist:
            data.append({
                "decision_id": self.decision_id,
                "asset": item.get("asset"),
                "setup_id": item.get("setup_id") or item.get("sinal_metodo"),
                "regime_multi": item.get("regime_multi"),
                "sinais_usados": item.get("sinais_usados"),
                "entry_price": item.get("entry_price"),
                "stop_price": item.get("stop_price"),
                "target_price": item.get("target_price"),
                "quantidade": item.get("quantidade_sugerida"),
                "capital_real": item.get("capital_real_utilizado"),
                "quality_score": item.get("quality_score"),
                "rr_ratio": item.get("risk_reward_ratio_real"),
                "timestamp": datetime.now().isoformat(),
            })
        with open(decisions_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[SYNC] {len(data)} decisoes em latest_decisions.json")

    def _is_d_minus_1_util(self, last_date_str: str) -> bool:
        """Validacao de D-1 util."""
        from datetime import date, timedelta
        target = date.today() - timedelta(days=1)
        while target.weekday() >= 5:
            target -= timedelta(days=1)
        try:
            last_date = datetime.strptime(last_date_str[:10], "%Y-%m-%d").date()
            return last_date >= target
        except:
            return False

    def trigger_auto_healing(self):
        """Auto-healing."""
        print("[AUTO-HEAL] Iniciando...")
        try:
            from src.core.incident_manager import IncidentManager
            return IncidentManager().auto_heal()
        except Exception as e:
            print(f"[AUTO-HEAL] Falha: {e}")
            return False

    def validate_env_variables_block_0(self):
        """Bloco 0: Validacao de variaveis criticas."""
        print("[BLOCO 0] Validando Cofre Institucional")
        
        # Diagnostico DATABASE_URL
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
    # MAIN FLOW — PIPELINE INSTITUCIONAL
    # =========================================================================

    def run_daily_flow(self):
        self.validate_env_variables_block_0()
        
        # ETAPA 1: CONTROL PLANE
        all_setups = self.control_plane.get_all_controls()["setups"]
        all_assets = [{"id": sid, **info} for sid, info in all_setups.items()]
        active_ids = [s["id"] for s in all_assets if s.get("status") == "ON"]
        
        self.trace.log("CONTROL_PLANE", len(all_assets), len(active_ids), 
                       len(all_assets) - len(active_ids), f"setups ON: {active_ids[:5]}...")
        
        print(f"[W4.INST] Decisao: {self.decision_id} | {len(active_ids)} setups ativos")
        
        # ETAPA 2: HEALTH CHECK
        health = self.guard.run_full_audit()
        if health["operational_status"] != "GO":
            self.trace.log("HEALTH", 1, 0, 1, f"NO-GO: {health}")
            print(f"[AVISO] NO-GO. Status: {health}")
            self.trigger_auto_healing()
            return {"status": "HALTED"}
        self.trace.log("HEALTH", 1, 1, 0, "GO")

        # ETAPA 3: DADOS (buscar sinais)
        signals = self._get_today_signals(active_ids)
        if not signals:
            self.trace.log("ABORT", 0, 0, 0, "Sem sinais")
            print("[AVISO] Sem sinais. Fluxo encerrado.")
            return {"status": "NO_SIGNALS"}
        
        # ETAPA 4: REGIME (enriquecer com regime multi-camada + composicao de sinais)
        enriched = self._enrich_with_regime(signals)
        
        # ETAPA 5: FILTRO (compatibilidade de regime)
        filtered = self._filter_by_regime(enriched)
        
        # ETAPA 6: SIZING (alocacao de capital)
        allocated = self._apply_sizing(filtered)
        
        # ETAPA 7: DASHBOARD SYNC
        selected = [a for a in allocated if a.get("allocation_status") == "SELECIONADO"]
        self._sync_to_dashboard(selected)

        # ETAPA 8: ENTREGA (Telegram + persistencia)
        delivery, shortlist = self.execute_delivery(allocated)
        print(f"[OK] Shortlist enviada. Ativos: {[s['asset'] for s in shortlist]}")
        
        return {
            "decision_id": self.decision_id,
            "pipeline": self.trace.to_dict(),
            "status": "COMPLETED"
        }

if __name__ == "__main__":
    orchestrator = DailyOperationalOrchestrator()
    orchestrator.run_daily_flow()
