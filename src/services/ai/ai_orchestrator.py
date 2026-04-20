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

    def _persist_log(self, request_data: dict, response_data: dict, model_used: str, fallback_reason: str = None):
        log_id = f"AILOG-{uuid.uuid4().hex[:8]}"
        payload = {
            "log_id": log_id,
            "timestamp": datetime.now().isoformat(),
            "model_used": model_used,
            "request": request_data,
            "response": response_data,
            "fallback_occurred": fallback_reason is not None,
            "fallback_reason": fallback_reason
        }
        
        # Arquivo Físico
        path = os.path.join(self.log_dir, f"{log_id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=4, ensure_ascii=False)
            
        # Tabela no Banco para Dashboard
        try:
            with self.db.get_session() as session:
                from sqlalchemy import text
                session.execute(text("""
                    CREATE TABLE IF NOT EXISTS ai_orchestrator_logs (
                        log_id VARCHAR(50) PRIMARY KEY,
                        model_used VARCHAR(50),
                        fallback_occurred BOOLEAN,
                        fallback_reason TEXT,
                        timestamp TIMESTAMP
                    )
                """))
                session.execute(text("""
                    INSERT INTO ai_orchestrator_logs (log_id, model_used, fallback_occurred, fallback_reason, timestamp)
                    VALUES (:id, :mod, :fb, :fb_rea, :ts)
                """), {
                    "id": log_id, "mod": model_used, "fb": payload["fallback_occurred"], 
                    "fb_rea": fallback_reason or "", "ts": datetime.now()
                })
                session.commit()
        except Exception as e:
            print(f"[AI ORCH] Erro ao persistir log no Banco: {e}")

    def _call_gemini(self, prompt: str) -> dict:
        if not self.genai:
            raise Exception("Gemini não configurado ou sem API Key.")
        model = self.genai.GenerativeModel("gemini-1.5-flash")
        inst = (
            "Responda apenas em JSON estrito.\n"
            "O JSON DEVE conter exatamente as seguintes chaves:\n"
            "- \"hipotese\" (string)\n"
            "- \"mutacao_proposta\" (string)\n"
            "- \"justificativa\" (string)\n"
            "- \"risco_esperado\" (string)\n"
            "- \"criterio_de_descarte\" (string)\n"
            "- \"decisao\" (string: 'CONTINUAR' ou 'ABORTAR')"
        )
        resp = model.generate_content(f"{inst}\n\n{prompt}", generation_config={"response_mime_type": "application/json"})
        return json.loads(resp.text)

    def _call_gpt_fallback(self, prompt: str) -> dict:
        if not self.openai_client:
            raise Exception("GPT-4 mini não configurado ou sem API Key.")
        inst = (
            "Responda apenas em JSON estrito com as chaves: "
            "hipotese, mutacao_proposta, justificativa, risco_esperado, criterio_de_descarte, decisao (CONTINUAR ou ABORTAR)."
        )
        resp = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": inst},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(resp.choices[0].message.content)

    def consult(self, prompt: str, context: dict) -> dict:
        fallback_reason = None
        model_used = "gemini-1.5-flash"
        
        try:
            response_data = self._call_gemini(prompt)
        except Exception as e:
            fallback_reason = f"Gemini falhou ({type(e).__name__}): {str(e)[:100]}. Roteando para GPT-4 mini."
            print(f"[AI ORCH] {fallback_reason}")
            model_used = "gpt-4o-mini"
            try:
                response_data = self._call_gpt_fallback(prompt)
            except Exception as e2:
                fallback_reason += f" | GPT também falhou: {str(e2)[:100]}"
                response_data = {"error": "All AI providers failed.", "verdict": "FAIL"}
                model_used = "FAILED"
                
        self._persist_log({"prompt": prompt, "context": context}, response_data, model_used, fallback_reason)
        return response_data

if __name__ == "__main__":
    ai = AIOrchestrator()
    print(ai.consult("Teste ping", {"action": "teste"}))
