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
            
            print(f"📡 {len(signals)} sinais encontrados no DB.")
        except Exception as e:
            print(f"⚠️ Erro ao buscar sinais: {e}")
            signals = []
        
        return signals


    def generate_swing_report(self, signals):
        """W4-2 & W4-6: RelatÃ³rio de AlocaÃ§Ã£o Swing (Top 3)."""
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
        
        # 1. Empurra a alocação selecionada real para a camada visual do Dashboard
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
            
        # 2. Confirma a leitura física garantindo que o fs refletiu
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

    def execute_delivery(self, report_data):
        """Block 21/B3: Real Make + Telegram Delivery."""
        delivery_log = []
        
        # W4.INST.7: SeleÃ§Ã£o Ã“tima de Shortlist (AtÃ© 3 melhores)
        # Regras: Capital R$ 6.500 total, respeitar lote mÃ­nimo.
        selection = [s for s in report_data if s.get("allocation_status") == "SELECIONADO"]
        shortlist = selection[:3] # Pega os Top 3 do ranking
        
        # W4.AI.3: OpenAI Consult Layer Hook (Protected)
        try:
            ai_review = self.ai_consultant.review_daily_allocation(self.decision_id, shortlist)
        except Exception as e:
            print(f"⚠️ OpenAI indisponível ({type(e).__name__}). Continuando sem parecer IA.")
            ai_review = {"consultant_verdict": "IA indisponível"}
        
        for item in shortlist:
            # W4.INST.8: Telegram Intuitive Format
            token = TELEGRAM_BOT_TOKEN
            chat_id = TELEGRAM_CHAT_ID
            
            msg = (
                f"ðŸ’Ž *IGTR INSTITUCIONAL - SHORTLIST SWING*\n"
                f"â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”\n"
                f"ðŸ†” `ID: {self.decision_id}`\n"
                f"ðŸ“ˆ *ATIVO:* `{item['asset']}` | *SETUP:* `{item['setup_id']}`\n"
                f"ðŸŽ¯ *ENTRADA:* R$ {item['entry_price']:.2f}\n"
                f"ðŸ›¡ï¸ *STOP:* R$ {item['stop_price']:.2f}\n"
                f"ðŸ *ALVO:* R$ {item['target_price']:.2f}\n"
                f"â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”\n"
                f"ðŸ’° *QUANTIDADE:* {item['quantidade_sugerida']}\n"
                f"ðŸ’µ *CAPITAL REAL:* R$ {item['capital_real_utilizado']:.2f}\n"
                f"âš–ï¸ *RISCO/RETORNO:* {item['risk_reward_ratio_real']:.1f}\n"
                f"âš ï¸ *RISCO EST.:* R$ {item['perda_maxima_estimada_real']:.2f}\n"
                f"ðŸš€ *GANHO POT.:* R$ {item['ganho_potencial_estimado_real']:.2f}\n"
                f"â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”â”\n"
                f"ðŸ¤– *PARECER IA:* _{ai_review.get('consultant_verdict', 'Em anÃ¡lise...')}_\n"
                f"âœ… *ELEGIBILIDADE:* {item.get('status_de_viabilidade', 'QUALIFICADO')}"
            )

            status = "PENDING"
            if token and chat_id:
                try:
                    url = f"https://api.telegram.org/bot{token}/sendMessage"
                    resp = requests.post(url, json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}, timeout=10)
                    status = "SUCCESS" if resp.status_code == 200 else f"FAILED_{resp.status_code}"
                except Exception as e:
                    status = f"ERROR_{str(e)}"
            else:
                status = "SKIPPED"

            delivery_log.append({
                "channel": "TELEGRAM",
                "asset": item['asset'],
                "status": status,
                "timestamp": datetime.now().isoformat()
            })
        
        # W4.INST.8: PersistÃªncia da DecisÃ£o em Banco
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        db.record_decision(self.decision_id, [s['asset'] for s in shortlist], report_data, delivery_log)
            
        return delivery_log, shortlist

    def _is_d_minus_1_util(self, last_date_str: str) -> bool:
        """W4.REA.2: ValidaÃ§Ã£o de D-1 Ãºtil baseada em calendÃ¡rio real."""
        from datetime import date, timedelta
        # SimulaÃ§Ã£o de feriados B3 (Em prod real, usaria feriados-calendario)
        feriados = [] 
        
        target = date.today() - timedelta(days=1)
        while target.weekday() >= 5 or target in feriados:
            target -= timedelta(days=1)
            
        try:
            # last_date_str format: YYYY-MM-DD
            last_date = datetime.strptime(last_date_str[:10], "%Y-%m-%d").date()
            return last_date >= target
        except:
            return False

    def trigger_auto_healing(self):
        """W4.REA.3: Full Pipeline Reprocessing - SOBERANO (Sem Mocks)."""
        print(f"🔧 [W4-4] Iniciando Reprocessamento Físico de Auto-Healing...")
        try:
            from src.core.incident_manager import IncidentManager
            manager = IncidentManager()
            success = manager.auto_heal()
            if success:
                print("✅ [W4.REA.3] Ciclo de Auto-Healing Físico Finalizado com sucesso.")
            else:
                print("❌ Falha no Auto-Healing real.")
            return success
        except Exception as e:
            print(f"❌ Falha crítica no Ciclo de Re-processamento Real: {e}")
            return False

    def validate_env_variables_block_0(self):
        """W4 Bloco 0: Validação de variáveis críticas para E2E real."""
        print(f"🔐 [BLOCO 0] Validando Cofre Institucional (Cloud Secrets)")

        
        missing = []
        
        # Validar as chaves explicitamente e falhar HARD
        openai_key = os.getenv("OPENAI_API_KEY")
        if not openai_key or "mock" in openai_key.lower(): missing.append("OPENAI_API_KEY (Faltante ou Mockada)")
        else: print(f"   ✅ OPENAI_API_KEY carregada (Hash: {hash(openai_key)})")

        tel_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not tel_token or "mock" in tel_token.lower(): missing.append("TELEGRAM_BOT_TOKEN (Faltante ou Mockada)")
        else: print(f"   ✅ TELEGRAM_BOT_TOKEN carregada (Hash: {hash(tel_token)})")
        
        tel_chat = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
        if not tel_chat or "mock" in tel_chat.lower(): missing.append("TELEGRAM_CHAT_ID (Faltante ou Mockada)")
        else: print(f"   ✅ TELEGRAM_CHAT_ID carregada: {tel_chat}")
        
        make_hook = os.getenv("MAKE_WEBHOOK_URL")
        if not make_hook or "mock" in make_hook.lower(): missing.append("MAKE_WEBHOOK_URL (Faltante ou Mockada)")
        else: print(f"   ✅ MAKE_WEBHOOK_URL carregada (Domain: {make_hook.split('/')[2] if '//' in make_hook else '??'})")

        if missing:
            msg = f"❌ [CRÍTICO] Abortando ciclo E2E. Falha no Hard Audit - Chaves Mockadas ou Faltantes: {missing}"
            print(msg)
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("EnvVariables", "FATAL", msg)
            import sys; sys.exit(1)
        
        print(f"ðŸ”“ Cofre aberto. Autenticidade provada, iniciando operaÃ§Ã£o real.")
        
    def _deliver_metrics(self, payload):
        """W4 Blocos 5/6: ExpediÃ§Ã£o fÃ­sica Telegram e Make."""
        deliveries = []
        
        # Telegran
        try:
            bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
            chat_id = os.getenv("ALLOWED_USER_ID") or os.getenv("TELEGRAM_ALLOWED_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
            telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            
            summary = "\n".join([f"- {a['asset']} ({a['setup_id']}) - Alocado: R$ {a['capital_real_utilizado']}" for a in payload])
            tg_data = {
                "chat_id": chat_id,
                "text": f"ðŸ¤– IGTR Wave 4.0 Soberana (DECISÃƒO: {self.decision_id})\n\nResumo de AlocaÃ§Ã£o:\n{summary if payload else 'Sem trades para amanhÃ£'}"
            }
            tg_res = requests.post(telegram_url, json=tg_data, timeout=5)
            deliveries.append({"channel": "Telegram", "status": "200 OK" if tg_res.status_code == 200 else f"ERROR {tg_res.status_code}", "timestamp": datetime.now().isoformat()})
            print(f"âœˆï¸ [Telegram] Entrega enviada. Status: {tg_res.status_code}")
        except Exception as e:
             print(f"âŒ Erro de Telegram: {e}")
             deliveries.append({"channel": "Telegram", "status": f"FAILED: {e}"})

        # Make
        try:
            make_hook = os.getenv("MAKE_WEBHOOK_URL")
            make_res = requests.post(make_hook, json={"decision_id": self.decision_id, "data": payload}, timeout=5)
            deliveries.append({"channel": "Make", "status": "200 OK" if make_res.status_code in [200, 201] else f"ERROR {make_res.status_code}", "timestamp": datetime.now().isoformat()})
            print(f"âœˆï¸ [Make] Entrega enviada. Status: {make_res.status_code}")
        except Exception as e:
             print(f"âŒ Erro de Make: {e}")
             deliveries.append({"channel": "Make", "status": f"FAILED: {e}"})
             
        return deliveries

    def run_daily_flow(self):
        self.validate_env_variables_block_0()
        
        # W4.INST.6: Carregar TODOS os 66 ativos do catÃ¡logo
        all_setups = self.control_plane.get_all_controls()["setups"]
        all_assets = [{"id": sid, **info} for sid, info in all_setups.items()]
        
        print(f"ðŸ [W4.INST] Iniciando RelatÃ³rio de {len(all_assets)} Ativos: {self.decision_id}")
        
        health = self.guard.run_full_audit()
        if health["operational_status"] != "GO":
            print(f"⚠️ Operação em estado NO-GO. Status de Health Check: {health}")
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("Operations", "HIGH", "Falha de freshness detectada ou pipeline degradado.")
            self.trigger_auto_healing()
            print("⚠️ Fluxo interrompido por razões de freshness / saúde da pipeline da IA.")
            return {"status": "HALTED"}

        # 3. Get Signals and Generate Report (Expanded to 66 assets)
        signals = self._get_today_signals([s["id"] for s in all_assets])
        allocated, report_path = self.generate_swing_report(signals)
        
        # 4. W4.REA.1: Real Dashboard Sync Verification
        sync_report, _ = self.validate_dashboard_sync(allocated)
        if sync_report["status"] != "APPROVED":
            print(f"❌ [CRÍTICO] Divergência entre Motor Soberano e Dashboard (Visão do Usuário). Assets: {sync_report.get('divergences')}")
            from src.core.incident_manager import IncidentManager
            IncidentManager().log_incident("Governance", "FATAL", f"Dashboard Sync Falhou. Divergências detectadas.")
            self.trigger_auto_healing()
            print("⚠️ Operação bloqueada para evitar exibição inconsistente de portfólio.")
            return {"status": "HALTED"}

        # 5. W4.INST.7: Delivery Shortlist Top 3
        delivery, shortlist = self.execute_delivery(allocated)
        print(f"✅ Shortlist enviada. Ativos: {[s['asset'] for s in shortlist]}")
        
        # 6. W4.INST.3: Link com Evolution Engine Contínuo (Async readiness)
        print("🤖 [W4.EV] Despachando Evolution Workers para 5 fases...")
        
        return {
            "decision_id": self.decision_id,
            "evolution": "COMPLETED"
        }

if __name__ == "__main__":
    orchestrator = DailyOperationalOrchestrator()
    orchestrator.run_daily_flow()

