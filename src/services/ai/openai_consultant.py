import os
import json
from datetime import datetime
from typing import List, Dict, Any


class OpenAIConsultant:
    """
    IGTR Institutional AI Audit Layer.
    Fallback chain: gpt-4o -> gpt-4o-mini -> offline verdict.
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if self.api_key:
            self.api_key = self.api_key.replace("\n", "").replace("\r", "").strip()
        
        self.client = None
        self.audit_log_dir = "evidence/ai_audit"
        self.payload_version = "2.0"
        os.makedirs(self.audit_log_dir, exist_ok=True)
        
        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                print("[OpenAI] Cliente inicializado com sucesso.")
            except Exception as e:
                print(f"[OpenAI] Falha ao inicializar cliente: {e}")
                self.client = None
        else:
            print("[OpenAI] OPENAI_API_KEY nao encontrada. Modo offline.")

    def _call_audit(self, classification: str, context_ids: dict, prompt: str) -> dict:
        """Chamada centralizada com fallback de modelo."""
        if not self.client:
            return self._offline_verdict(classification, context_ids)
        
        # Tentar gpt-4o primeiro, fallback para gpt-4o-mini
        models = ["gpt-4o-mini", "gpt-4o"]
        last_error = None
        
        for model in models:
            start_t = datetime.now()
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system", 
                            "content": (
                                "Voce e o auditor institucional do IGTR. "
                                "Analise a estrutura, alocacao e mutacao dos algoritmos e retorne um JSON com: "
                                "consultant_verdict (texto curto), risk_flags (lista), "
                                "proposed_hypothesis (texto longo descrevendo o q fazer na proxima fase de evolucao), "
                                "correlation_warning (bool), recommendation (texto)."
                            )
                        },
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    max_tokens=2000,
                    timeout=30
                )
                end_t = datetime.now()
                dur = int((end_t - start_t).total_seconds() * 1000)
                
                result = json.loads(response.choices[0].message.content)
                usage = response.usage
                
                stats = {
                    "token_count_in": getattr(usage, "prompt_tokens", 0),
                    "token_count_out": getattr(usage, "completion_tokens", 0),
                    "token_count_total": getattr(usage, "total_tokens", 0),
                    "duration_ms": dur
                }
                
                self._log_audit(classification, context_ids, prompt, result, model, stats=stats)
                print(f"[OpenAI] Resposta recebida via {model}. Tokens: {stats['token_count_total']}")
                return result
                
            except Exception as e:
                last_error = e
                print(f"[OpenAI] Falha com {model}: {type(e).__name__}: {str(e)[:100]}")
                continue
        
        # Se todos falharam, log e retorno offline
        print(f"[OpenAI] Todos os modelos falharam. Ultimo erro: {last_error}")
        return self._offline_verdict(classification, context_ids)

    def _offline_verdict(self, classification: str, context_ids: dict) -> dict:
        """Veredito offline quando IA nao esta disponivel."""
        return {
            "consultant_verdict": "Parecer automatico (IA offline): alocacao segue regras do Control Plane sem revisao humana.",
            "risk_flags": ["IA_OFFLINE"],
            "correlation_warning": False,
            "recommendation": "Revisar manualmente antes de executar.",
            "model": "offline",
            "timestamp": datetime.now().isoformat()
        }

    def _log_audit(self, classification: str, ids: dict, req: str, res: dict, model: str = "unknown", stats: dict = None):
        """Persiste log de auditoria no PostgreSQL SovereignEngine."""
        import hashlib
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        
        if stats is None:
            stats = {"token_count_in": 0, "token_count_out": 0, "token_count_total": 0, "duration_ms": 0}
            
        req_hash = hashlib.sha256(req.encode('utf-8')).hexdigest()[:64]
        
        try:
            db = SovereignDatabaseManager()
            with db.get_session() as s:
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
                    "req_id": f"REQ_{classification}_{ids.get('decision_id', 'NA')}",
                    "prov": "OPENAI" if model != "offline" else "OFFLINE",
                    "mod": model,
                    "fase": ids.get("phase", "AUDIT"),
                    "jid": str(ids.get("job_id", "")),
                    "sid": str(ids.get("setup_id", "")),
                    "cid": str(ids.get("decision_id", "")),
                    "phash": req_hash,
                    "tin": stats.get("token_count_in", 0),
                    "tout": stats.get("token_count_out", 0),
                    "ttot": stats.get("token_count_total", 0),
                    "psum": req[:999],
                    "rjson": json.dumps(res),
                    "hypo": res.get("proposed_hypothesis", ""),
                    "rflag": json.dumps(res.get("risk_flags", [])),
                    "dur": stats.get("duration_ms", 0),
                    "stat": "SUCCESS" if model != "offline" else "FAILED",
                    "fb_occ": model == "offline",
                    "fb_rsn": "Model connection timeout or missing key." if model == "offline" else ""
                })
                s.commit()
        except Exception as e:
            print(f"[AI TRACKER DB ERRO] Nao foi possivel escrever log na base de dados: {e}")

    def review_allocation(self, decision_id: str, selection: list) -> dict:
        """Analisa a alocacao e retorna parecer."""
        # Criar resumo limpo para o prompt (sem dados enormes)
        summary = []
        for s in selection:
            summary.append({
                "asset": s.get("asset"),
                "setup": s.get("setup_id"),
                "entry": s.get("entry_price"),
                "stop": s.get("stop_price"),
                "target": s.get("target_price"),
                "rr": s.get("risk_reward_ratio_real"),
                "capital": s.get("capital_real_utilizado")
            })
        
        prompt = (
            f"Decision ID: {decision_id}\n"
            f"Analise esta alocacao de swing trade e identifique: "
            f"correlacoes entre ativos, riscos de concentracao, e de um veredito geral.\n\n"
            f"Alocacao:\n{json.dumps(summary, indent=2)}"
        )
        return self._call_audit("RECOMMENDATION", {"decision_id": decision_id}, prompt)

    def review_daily_allocation(self, decision_id: str, selection: list) -> dict:
        """Compatibilidade para uso no orquestrador."""
        return self.review_allocation(decision_id, selection)

    def test_connection(self) -> dict:
        """Teste minimo de conectividade."""
        if not self.client:
            return {"status": "OFFLINE", "error": "No API key or client"}
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": "Responda apenas: OK"}],
                max_tokens=5,
                timeout=10
            )
            return {
                "status": "ONLINE",
                "model": "gpt-4o-mini",
                "response": response.choices[0].message.content
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": f"{type(e).__name__}: {str(e)[:200]}"
            }


if __name__ == "__main__":
    consultant = OpenAIConsultant()
    result = consultant.test_connection()
    print(f"[TESTE] OpenAI: {result}")
