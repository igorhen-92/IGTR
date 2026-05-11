import os
import json
import uuid
from datetime import datetime
from src.core.database_manager import SovereignDatabaseManager

class AIOrchestrator:
    """
    Orquestração oficial de LLM do Render-Brain.
    Primary: Gemini (Flash/Pro)
    Fallback: GPT-4 mini
    """
    def __init__(self):
        self.db = SovereignDatabaseManager()
        self.log_dir = "evidence/ai_orchestration"
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.gemini_key = os.getenv("GOOGLE_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")

        if self.gemini_key:
            import google.generativeai as genai
            genai.configure(api_key=self.gemini_key)
            self.genai = genai
        else:
            self.genai = None

        if self.openai_key:
            from openai import OpenAI
            self.openai_client = OpenAI(api_key=self.openai_key)
        else:
            self.openai_client = None

        self._consecutive_failures = 0
        self._circuit_open_until = None
        self._circuit_cooldown_seconds = 30

    def _check_budget(self):
        # Tracking de tokens diario por seguranca (Hard Cap 33 Milhoes ~ R$ 50)
        max_daily_tokens = 33000000
        try:
            with self.db.get_session() as session:
                from sqlalchemy import text
                res = session.execute(text("SELECT COALESCE(SUM(ttot), 0) FROM ops.llm_telemetry WHERE DATE(created_at) = CURRENT_DATE")).scalar()
                if res and res > max_daily_tokens:
                    raise SystemExit("[FATAL] 🛑 HARD CAP FINANCEIRO ATINGIDO (> R$ 50.00 no dia). Orquestrador de IA Desligado para evitar ruina de Cloud.")
        except SystemExit:
            raise
        except Exception as e:
            pass # Ignorar erros de DB aqui pra nao travar se a tabela telemetry estiver offline

    def _check_circuit(self):
        self._check_budget()
        if self._circuit_open_until:
            if datetime.now() < self._circuit_open_until:
                raise Exception("CIRCUIT BREAKER OPEN: Bloqueando chamadas Gemini para evitar banimento (429/503).")
            else:
                self._circuit_open_until = None
                self._consecutive_failures = 0

    def _record_success(self):
        self._consecutive_failures = 0

    def _record_failure(self):
        from datetime import timedelta
        self._consecutive_failures += 1
        if self._consecutive_failures >= 3:
            self._circuit_open_until = datetime.now() + timedelta(seconds=self._circuit_cooldown_seconds)
            print(f"[AI ORCH] CIRCUIT BREAKER TRIP. Desarmando Gemini por {self._circuit_cooldown_seconds}s.")

    def _persist_log(self, request_data: dict, response_data: dict, model_used: str, fallback_reason: str = None, stats: dict = None):
        import hashlib
        log_id = f"AILOG-{uuid.uuid4().hex[:8]}"
        
        if stats is None:
            stats = {"token_count_in": 0, "token_count_out": 0, "token_count_total": 0, "duration_ms": 0}
            
        req_hash = hashlib.sha256(str(request_data).encode('utf-8')).hexdigest()[:64]
        ctx = request_data.get("context", {})
        
        try:
            with self.db.get_session() as s:
                from sqlalchemy import text
                s.execute(text("""
                    INSERT INTO ai.ai_request_logs (
                        ai_request_id, provider, modelo, fase, job_id, setup_id, 
                        correlation_id, payload_hash, token_count_in, token_count_out, 
                        token_count_total, prompt_summary, response_json, proposed_hypothesis, 
                        risk_flags_json, duration_ms, status, started_at, finished_at, 
                        fallback_occurred, fallback_reason
                    ) VALUES (
                        :req_id, :prov, :mod, :fase, :jid, :sid,
                        :cid, :phash, :tin, :tout,
                        :ttot, :psum, :rjson, :hypo,
                        :rflag, :dur, :stat, NOW(), NOW(),
                        :fb_occ, :fb_rsn
                    )
                """), {
                    "req_id": log_id,
                    "prov": "GEMINI" if "gemini" in model_used else ("OPENAI" if "gpt" in model_used else "FAILED"),
                    "mod": model_used,
                    "fase": str(ctx.get("phase", "EVOLUTION")),
                    "jid": str(ctx.get("job_id", "")),
                    "sid": str(ctx.get("setup_id", "")),
                    "cid": str(ctx.get("asset", "")),
                    "phash": req_hash,
                    "tin": stats.get("token_count_in", 0),
                    "tout": stats.get("token_count_out", 0),
                    "ttot": stats.get("token_count_total", 0),
                    "psum": str(request_data.get("prompt", ""))[:999],
                    "rjson": json.dumps(response_data),
                    "hypo": response_data.get("hipotese", ""),
                    "rflag": json.dumps({}), # AI Orch doesn't do risk_flags currently
                    "dur": stats.get("duration_ms", 0),
                    "stat": "SUCCESS" if model_used != "FAILED" else "FAILED",
                    "fb_occ": fallback_reason is not None,
                    "fb_rsn": fallback_reason or ""
                })
                s.commit()
        except Exception as e:
            print(f"[AI ORCH DB] Erro de SQL Tracking LLM: {e}")

    def _call_gemini(self, prompt: str) -> dict:
        if not self.genai:
            raise Exception("Gemini não configurado ou sem API Key.")
        model = self.genai.GenerativeModel("gemini-1.5-flash")
        inst = (
            "Responda apenas em JSON estrito.\n"
            "O JSON DEVE conter exatamente as seguintes chaves:\n"
            "- \"hipotese\" (string)\n"
            "- \"mutacao\" (objeto JSON contendo as chaves numéricas ou literais a serem alteradas cirurgicamente)\n"
            "- \"ai_request_log\" (string contendo a Explicit Assumption detalhada)\n"
            "- \"risco_esperado\" (string)\n"
            "- \"criterio_de_descarte\" (string)\n"
            "- \"decisao\" (string: 'CONTINUAR' ou 'ABORTAR')"
        )
        resp = model.generate_content(f"{inst}\n\n{prompt}", generation_config={"response_mime_type": "application/json"})
        
        usage = getattr(resp, "usage_metadata", None)
        stats = {
            "token_count_in": getattr(usage, "prompt_token_count", 0) if usage else 0,
            "token_count_out": getattr(usage, "candidates_token_count", 0) if usage else 0,
            "token_count_total": getattr(usage, "total_token_count", 0) if usage else 0,
        }
        return json.loads(resp.text), stats

    def _call_gpt_fallback(self, prompt: str) -> dict:
        if not self.openai_client:
            print("[AI ORCH] GPT-4 API Key MISSING. Returning Local MOCK for Smoke Run.")
            import random
            return {
                "hipotese": "Mock hypothesis due to missing API keys. Explorando Sinais e Saidas.",
                "mutacao": {
                    "SinaisPro": {
                        "sma_fast": random.randint(3, 15),
                        "sma_slow": random.randint(16, 50)
                    },
                    "SaidasPro": {
                        "tp_pct": round(random.uniform(0.04, 0.12), 3), 
                        "sl_pct": round(random.uniform(0.02, 0.05), 3)
                    }
                },
                "ai_request_log": "Ajuste simulado de TP, SL e EMAs para manter diversidade genetica no motor local.",
                "risco_esperado": "Controlado",
                "criterio_de_descarte": "Se drawdown > 10%",
                "decisao": "CONTINUAR"
            }, {"token_count_in": 10, "token_count_out": 10, "token_count_total": 20}
            
        inst = (
            "Você é o Cientista Chefe PHD Institucional (IGTR). "
            "Responda apenas em JSON estrito com as chaves: "
            "hipotese (string), mutacao (objeto JSON com os parametros alterados), ai_request_log (string), risco_esperado, criterio_de_descarte, decisao (CONTINUAR ou ABORTAR), hipoteses_testadas (array de objetos contendo variavel_isolada, condicao_mercado_alvo e efeito_esperado)."
        )
        resp = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": inst},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        data = json.loads(resp.choices[0].message.content)
        usage = getattr(resp, "usage", None)
        stats = {
            "token_count_in": getattr(usage, "prompt_tokens", 0) if usage else 0,
            "token_count_out": getattr(usage, "completion_tokens", 0) if usage else 0,
            "token_count_total": getattr(usage, "total_tokens", 0) if usage else 0,
        }
        return data, stats

    def consult(self, prompt: str, context: dict) -> dict:
        fallback_reason = None
        model_used = "gemini-1.5-flash"
        stats = {"token_count_in": 0, "token_count_out": 0, "token_count_total": 0, "duration_ms": 0}
        
        start_t = datetime.now()
        
        try:
            self._check_circuit()
            response_data, req_stats = self._call_gemini(prompt)
            stats.update(req_stats)
            self._record_success()
        except Exception as e:
            self._record_failure()
            fallback_reason = f"Gemini falhou ({type(e).__name__}): {str(e)[:100]}. Roteando para GPT-4 mini."
            print(f"[AI ORCH] {fallback_reason}")
            model_used = "gpt-4o-mini"
            try:
                response_data, req_stats = self._call_gpt_fallback(prompt)
                stats.update(req_stats)
            except Exception as e2:
                fallback_reason += f" | GPT também falhou: {str(e2)[:100]}"
                response_data = {"error": "All AI providers failed.", "verdict": "FAIL"}
                model_used = "FAILED"
                
        dur = int((datetime.now() - start_t).total_seconds() * 1000)
        stats["duration_ms"] = dur
                
        self._persist_log({"prompt": prompt, "context": context}, response_data, model_used, fallback_reason, stats)
        return response_data

if __name__ == "__main__":
    ai = AIOrchestrator()
    print(ai.consult("Teste ping", {"action": "teste"}))
