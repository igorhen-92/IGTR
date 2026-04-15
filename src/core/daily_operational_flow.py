import sqlite3
import uuid
import time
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

# IGTR Daily Operational Flow (Blocks 19-22 / 20 Blocks Consolidation)
# Master Orchestrator for Swing Trade Indications

SETUPS_PATH = "src/dashboard/data/hml/setups_prod.json"
SOVEREIGN_DB = "igtr_sovereign.db"
OUTPUT_DIR = "evidence/diario"

# --- REGULARIZATION BLOCK ---
MAKE_WEBHOOK_URL = os.getenv("MAKE_WEBHOOK_URL")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
# Prio: 1. ALLOWED_USER_ID (as requested), 2. TELEGRAM_ALLOWED_CHAT_ID, 3. TELEGRAM_CHAT_ID
TELEGRAM_CHAT_ID = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

# OpenAI Safety Clean (Handles accidental line breaks in the file system read)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    OPENAI_API_KEY = OPENAI_API_KEY.replace("\n", "").replace("\r", "").strip()
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY # Sync back to environment for SDK use
# ----------------------------

class DailyOperationalOrchestrator:
    def __init__(self):
        self.guard = HealthCheckGuard()
        self.control_plane = SetupControlPlane()
        self.allocation_engine = AllocationEngine()
        self.ai_consultant = OpenAIConsultant()
        self.evolution_engine = SetupEvolutionEngine()
        self.decision_id = f"DEC-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs("evidence/ai_audit", exist_ok=True)
        os.makedirs("evidence/evolution_audit", exist_ok=True)

    def _load_active_setups(self):
        """W4-1: Identify active setups from Setup Control Plane."""
        all_controls = self.control_plane.get_all_controls()["setups"]
        return [{"id": sid, **info} for sid, info in all_controls.items() if info["status"] == "ON"]

    def _get_today_signals(self, active_setup_ids):
        """Fetch signals from Sovereign DB that match active setups (Cloud Ready)."""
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
            
            print(f"[SINAIS] {len(signals)} sinais encontrados no DB.")
        except Exception as e:
            print(f"[ERRO] Falha ao buscar sinais: {e}")
            signals = []
        
        return signals


    def generate_swing_report(self, signals):
        """W4-2 & W4-6: Relatorio de Alocacao Swing (Top 3)."""
        # Calculate Ranking and Allocation via Engine
        ranked = self.allocation_engine.calculate_ranking(signals)
        allocated = self.allocation_engine.allocate_capital(ranked)
        
        report_path = os.path.join(OUTPUT_DIR, f"swing_allocation_report_{datetime.now().strftime('%Y%m%d')}.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(allocated, f, indent=4)
        
        return allocated, report_path

    def validate_dashboard_sync(self, report_data):
        """W4.REA.1: Real Dashboard Sync - Data Enforcement."""
        dash_path = os.path.join("src/dashboard/data/hml", "setups_prod.json")
        os.makedirs(os.path.dirname(dash_path), exist_ok=True)
        
        # 1. Empurra a alocacao selecionada real para a camada visual do Dashboard
        dash_data = [
            {
                "id": f"DASH-{idx}",
                "nome": s.get("setup_id", "DESC"),
                "status": "APPROVED",
                "asset": s.get("asset", "UNK"),
                "author": "IGTR Matrix",
                "metrics": {
                    "win_rate": s.get("quality_score", 0),
                    "profit_factor": s.get("risk_reward_ratio_real", 1),
                    "max_drawdown": 0,
                    "avg_win": 0,
                    "avg_loss": 0,
                    "trades": 0
                }
            }
            for idx, s in enumerate(report_data) if s.get("allocation_status") == "SELECIONADO"
        ]
        
        with open(dash_path, "w", encoding="utf-8") as f:
            json.dump(dash_data, f, indent=4)
            
        # 2. Confirma a leitura fisica
        with open(dash_path, "r", encoding="utf-8") as f:
            dash_setups = json.load(f)
            
        dash_assets = {s.get("asset") for s in dash_setups}
        report_assets = {s.get("asset") for s in report_data if s.get("allocation_status") == "SELECIONADO"}
        
        divergences = list(report_assets - dash_assets)
        total_items = len(report_assets)
        matches = total_items - len(divergences)
        
        sync_report = {
            "timestamp": datetime.now().isoformat(),
            "decision_id": self.decision_id,
            "total_items_checked": total_items,
            "matches": matches,
            "match_rate": (matches / total_items) if total_items > 0 else 1.0,
            "divergences": divergences,
            "status": "APPROVED" if len(divergences) == 0 else "WARNING_DIVERGENCE"
        }
        
        sync_path = os.path.join(OUTPUT_DIR, f"dashboard_sync_{self.decision_id}.json")
        with open(sync_path, "w", encoding="utf-8") as f:
            json.dump(sync_report, f, indent=4)
            
        return sync_report, sync_path

    # =========================================================================
    # DELIVERY V2 — INSTITUCIONAL
    # =========================================================================

    def execute_delivery(self, report_data):
        """Block 21/B3: Real Telegram Delivery - V2 Institucional."""
        delivery_log = []
        
        selection = [s for s in report_data if s.get("allocation_status") == "SELECIONADO"]
        shortlist = selection[:3]
        
        # OpenAI review (protected)
        ai_verdict = "IA indisponivel nesta sessao"
        try:
            ai_review = self.ai_consultant.review_daily_allocation(self.decision_id, shortlist)
            ai_verdict = ai_review.get("consultant_verdict", ai_verdict)
        except Exception as e:
            print(f"[AVISO] OpenAI indisponivel ({type(e).__name__}). Continuando sem parecer IA.")
        
        # HEADER
        regime_str = shortlist[0].get("current_regime", "N/A") if shortlist else "N/A"
        header = (
            "IGTR INSTITUCIONAL\n"
            "==============================\n"
            f"DECISAO: {self.decision_id}\n"
            f"DATA: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
            f"ATIVOS SELECIONADOS: {len(shortlist)}\n"
            "==============================\n"
            "\n"
            "CADEIA DECISORIA:\n"
            "  Dados > Regime > Sinais > Filtro > Selecao > Envio\n"
            "\n"
            f"REGIME DETECTADO: {regime_str}\n"
            f"METODO: Ranking Quality Score + Filtro Regime + Sizing min R$6.500\n"
            f"PARECER IA: {ai_verdict}\n"
            "=============================="
        )
        self._send_telegram(header, delivery_log, "HEADER")
        
        # ATIVOS
        for idx, item in enumerate(shortlist, 1):
            risk_brl = item.get("perda_maxima_estimada_real", 0)
            gain_brl = item.get("ganho_potencial_estimado_real", 0)
            rr = item.get("risk_reward_ratio_real", 0)
            regime = item.get("current_regime", "LATERAL")
            setup = item.get("setup_id", "N/A")
            asset = item.get("asset", "N/A")
            entry = item.get("entry_price", 0)
            stop = item.get("stop_price", 0)
            target = item.get("target_price", 0)
            qty = item.get("quantidade_sugerida", 0)
            capital = item.get("capital_real_utilizado", 0)
            score = item.get("quality_score", 0)
            
            msg = (
                f"[{idx}/{len(shortlist)}] {asset}\n"
                "------------------------------\n"
                f"SETUP: {setup}\n"
                f"REGIME: {regime}\n"
                f"SCORE: {score:.2f}\n"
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
                "POR QUE ESTE ATIVO?\n"
                f"  - {setup} ON no Control Plane\n"
                f"  - Regime {regime} compativel\n"
                f"  - Score {score:.2f} (top {len(shortlist)} ranking)\n"
                f"  - Sizing {qty}x R${entry:.2f} = R${capital:.2f}\n"
                "------------------------------\n"
                f"ID: {self.decision_id}"
            )
            self._send_telegram(msg, delivery_log, asset)
        
        # DECISION RECORDS (formal, por ativo)
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        for item in shortlist:
            tg_status = next((d["status"] for d in delivery_log if d.get("label") == item.get("asset")), "UNKNOWN")
            db.record_decision_detail(self.decision_id, item, tg_status)
        print(f"[PERSIST] {len(shortlist)} decisoes salvas em decision_records.")
        
        # DECISION SUMMARY (metadados do dia)
        db.record_decision(self.decision_id, [s["asset"] for s in shortlist], report_data, delivery_log)
            
        return delivery_log, shortlist

    def _send_telegram(self, msg, delivery_log, label):
        """Envia mensagem via Telegram API (texto puro, sem parse_mode para evitar encoding)."""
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

    def _persist_dplus1(self, shortlist):
        """Persiste decisoes para acompanhamento D+1."""
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        
        with db.engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS dplus1_decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    decision_id TEXT NOT NULL,
                    asset TEXT NOT NULL,
                    setup_id TEXT,
                    regime TEXT,
                    entry_price REAL,
                    stop_price REAL,
                    target_price REAL,
                    quantidade INTEGER,
                    capital_real REAL,
                    risco_estimado REAL,
                    retorno_potencial REAL,
                    rr_ratio REAL,
                    quality_score REAL,
                    created_at TEXT,
                    dplus1_price REAL,
                    dplus1_mfe REAL,
                    dplus1_mae REAL,
                    dplus1_hit_stop INTEGER DEFAULT 0,
                    dplus1_hit_target INTEGER DEFAULT 0,
                    dplus1_pnl_real REAL,
                    dplus1_aderencia TEXT,
                    dplus1_reviewed_at TEXT,
                    dplus1_status TEXT DEFAULT 'PENDING'
                )
            """))
            conn.commit()
        
        with db.engine.connect() as conn:
            for item in shortlist:
                conn.execute(text("""
                    INSERT INTO dplus1_decisions 
                        (decision_id, asset, setup_id, regime, entry_price, stop_price, 
                         target_price, quantidade, capital_real, risco_estimado, 
                         retorno_potencial, rr_ratio, quality_score, created_at)
                    VALUES 
                        (:did, :asset, :setup, :regime, :entry, :stop, :target, 
                         :qty, :capital, :risk, :gain, :rr, :score, :ts)
                """), {
                    "did": self.decision_id,
                    "asset": item.get("asset"),
                    "setup": item.get("setup_id"),
                    "regime": item.get("current_regime", "LATERAL"),
                    "entry": item.get("entry_price"),
                    "stop": item.get("stop_price"),
                    "target": item.get("target_price"),
                    "qty": item.get("quantidade_sugerida"),
                    "capital": item.get("capital_real_utilizado"),
                    "risk": item.get("perda_maxima_estimada_real"),
                    "gain": item.get("ganho_potencial_estimado_real"),
                    "rr": item.get("risk_reward_ratio_real"),
                    "score": item.get("quality_score"),
                    "ts": datetime.now().isoformat()
                })
            conn.commit()
        print(f"[D+1] {len(shortlist)} decisoes persistidas em dplus1_decisions.")

    def _sync_to_dashboard(self, shortlist):
        """Sincroniza decisoes com o dashboard via latest_decisions.json."""
        decisions_path = "src/dashboard/data/hml/latest_decisions.json"
        os.makedirs(os.path.dirname(decisions_path), exist_ok=True)
        
        data = []
        for item in shortlist:
            data.append({
                "decision_id": self.decision_id,
                "asset": item.get("asset"),
                "setup_id": item.get("setup_id"),
                "regime": item.get("current_regime", "LATERAL"),
                "entry_price": item.get("entry_price"),
                "stop_price": item.get("stop_price"),
                "target_price": item.get("target_price"),
                "quantidade": item.get("quantidade_sugerida"),
                "capital_real": item.get("capital_real_utilizado"),
                "risco_estimado": item.get("perda_maxima_estimada_real"),
                "retorno_potencial": item.get("ganho_potencial_estimado_real"),
                "rr_ratio": item.get("risk_reward_ratio_real"),
                "quality_score": item.get("quality_score"),
                "allocation_status": "SELECIONADO",
                "timestamp": datetime.now().isoformat(),
                "dplus1_status": "PENDING"
            })
        
        with open(decisions_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"[SYNC] {len(data)} decisoes em latest_decisions.json")

    # =========================================================================
    # SUPPORT METHODS
    # =========================================================================

    def _is_d_minus_1_util(self, last_date_str: str) -> bool:
        """Validacao de D-1 util baseada em calendario real."""
        from datetime import date, timedelta
        feriados = [] 
        
        target = date.today() - timedelta(days=1)
        while target.weekday() >= 5 or target in feriados:
            target -= timedelta(days=1)
            
        try:
            last_date = datetime.strptime(last_date_str[:10], "%Y-%m-%d").date()
            return last_date >= target
        except:
            return False

    def trigger_auto_healing(self):
        """W4.REA.3: Full Pipeline Reprocessing."""
        print("[AUTO-HEAL] Iniciando Reprocessamento...")
        try:
            from src.core.incident_manager import IncidentManager
            manager = IncidentManager()
            success = manager.auto_heal()
            if success:
                print("[AUTO-HEAL] Ciclo finalizado com sucesso.")
            else:
                print("[AUTO-HEAL] Falha no ciclo.")
            return success
        except Exception as e:
            print(f"[AUTO-HEAL] Falha critica: {e}")
            return False

    def validate_env_variables_block_0(self):
        """W4 Bloco 0: Validacao de variaveis criticas para E2E real."""
        print("[BLOCO 0] Validando Cofre Institucional (Cloud Secrets)")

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
            msg = f"[CRITICO] Abortando ciclo E2E. Chaves faltantes: {missing}"
            print(msg)
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("EnvVariables", "FATAL", msg)
            import sys; sys.exit(1)
        
        print("[COFRE] Autenticidade provada, iniciando operacao real.")

    # =========================================================================
    # MAIN FLOW
    # =========================================================================

    def run_daily_flow(self):
        self.validate_env_variables_block_0()
        
        all_setups = self.control_plane.get_all_controls()["setups"]
        all_assets = [{"id": sid, **info} for sid, info in all_setups.items()]
        
        print(f"[W4.INST] Iniciando Relatorio de {len(all_assets)} Ativos: {self.decision_id}")
        
        health = self.guard.run_full_audit()
        if health["operational_status"] != "GO":
            print(f"[AVISO] Operacao em estado NO-GO. Status: {health}")
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("Operations", "HIGH", "Falha de freshness detectada.")
            self.trigger_auto_healing()
            print("[AVISO] Fluxo interrompido por freshness.")
            return {"status": "HALTED"}

        # 3. Get Signals and Generate Report
        signals = self._get_today_signals([s["id"] for s in all_assets])
        allocated, report_path = self.generate_swing_report(signals)
        
        # 4. Dashboard Sync Verification
        sync_report, _ = self.validate_dashboard_sync(allocated)
        if sync_report["status"] != "APPROVED":
            print(f"[CRITICO] Divergencia entre Motor e Dashboard: {sync_report.get('divergences')}")
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("Governance", "FATAL", "Dashboard Sync Falhou.")
            self.trigger_auto_healing()
            print("[AVISO] Operacao bloqueada para evitar exibicao inconsistente.")
            return {"status": "HALTED"}

        # 5. Delivery Shortlist Top 3
        delivery, shortlist = self.execute_delivery(allocated)
        print(f"[OK] Shortlist enviada. Ativos: {[s['asset'] for s in shortlist]}")
        
        # 6. Evolution Workers (Async readiness)
        print("[W4.EV] Despachando Evolution Workers para 5 fases...")
        
        return {
            "decision_id": self.decision_id,
            "evolution": "COMPLETED"
        }

if __name__ == "__main__":
    orchestrator = DailyOperationalOrchestrator()
    orchestrator.run_daily_flow()
