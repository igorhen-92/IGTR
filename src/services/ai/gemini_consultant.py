import os
import json
from datetime import datetime
from typing import List, Dict, Any

class GeminiConsultant:
    """
    IGTR Institutional AI Evolution Layer.
    Provedor Oficial Exigido pelo Render-Brain: Google Gemini.
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            self.api_key = self.api_key.replace("\n", "").replace("\r", "").strip()
        
        self.client = None
        self.audit_log_dir = "evidence/gemini_audit"
        self.payload_version = "3.0" # Evolucao Arquitetura Cúbica
        os.makedirs(self.audit_log_dir, exist_ok=True)
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.genai = genai
                print("[Gemini] Cliente inicializado com sucesso.")
            except Exception as e:
                print(f"[Gemini] Falha ao inicializar SDK: {e}")
                self.genai = None
        else:
            print("[Gemini] GOOGLE_API_KEY nao encontrada. Modo Mock Governança.")
            self.genai = None

    def _log_audit(self, context_id: str, prompt: str, response_text: str, model_name: str, cost_proxy: int = 0):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_name = f"AUDIT_GEMINI_{context_id}_{timestamp}.json"
        path = os.path.join(self.audit_log_dir, log_name)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({
                    "context_id": context_id, 
                    "version": self.payload_version, 
                    "model": model_name,
                    "prompt_size": len(prompt),
                    "response": response_text,
                    "estimated_tokens_cost": cost_proxy
                }, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _call_gemini(self, prompt: str, model_name: str = "gemini-1.5-flash", context_id: str = "UNKWN") -> dict:
        """Chamada centralizada para o provedor."
        "Retorna dicionario parseado e bubbla os erros se der limit/falha."
        """
        if not self.genai:
            # Requisito: Mock/Fallback documentado se chave off para governança testar sem chave.
            self._log_audit(context_id, prompt, "OFFLINE_FALLBACK", "offline", 0)
            return {"status": "SUCCESS", "verdict": "APROVADO_OFFLINE", "recommendation": "Aumentar Sharpe", "params_mutation": {"window": 20}}
            
        model = self.genai.GenerativeModel(model_name)
        system_instruction = "Voce é o Diretor Algoritmico Institucional do IGTR. Responda ESTRITAMENTE em formato JSON."
        full_prompt = f"{system_instruction}\n\n{prompt}"
        
        try:
            response = model.generate_content(
                full_prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            parsed = json.loads(response.text)
            
            # Audit Trail
            self._log_audit(context_id, prompt, response.text, model_name, cost_proxy=len(full_prompt)//4)
            return parsed
        except Exception as e:
            # Em conformidade, a Falha precisa bolhar (bubble up) pra criar incidente
            self._log_audit(context_id, prompt, f"ERROR: {str(e)}", model_name, 0)
            raise RuntimeError(f"Gemini API Failure no modelo {model_name}: {str(e)}")

    def plan_evolution(self, asset: str, current_metrics: dict) -> dict:
        """FASE 1: Planejamento (Gemini)"""
        prompt = (
            f"Ativo: {asset}\n"
            f"Metricas Atuais: {json.dumps(current_metrics)}\n"
            "Gere o planejamento base de evolucao. Retorne JSON: {'verdict': 'str', 'recommendation': 'str', 'params_mutation': {}}"
        )
        return self._call_gemini(prompt, model_name="gemini-1.5-pro-latest", context_id=f"PLAN_{asset}")

    def refine_evolution(self, asset: str, variants_metrics: list, market_data_patterns: str) -> dict:
        """FASE 2 a 4: Refinamento (Gemini Flash/Mini) cruzando market data."""
        prompt = (
            f"Ativo: {asset}\n"
            f"Market Data Patterns Detectados: {market_data_patterns}\n"
            f"Metricas das 10 Variantes Atuais: {json.dumps(variants_metrics)}\n"
            "Refine os parametros avaliando quais padroes de mercado pioram o setup. "
            "Retorne JSON: {'verdict': 'str', 'bad_patterns': ['str'], 'good_patterns': ['str'], 'params_mutation': {}}"
        )
        return self._call_gemini(prompt, model_name="gemini-1.5-flash", context_id=f"REFINE_{asset}")

    def test_connection(self) -> dict:
        if not self.genai:
            return {"status": "OFFLINE", "error": "No API key ou modulo"}
        try:
            model = self.genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content("Responda JSON com {'status': 'OK'}", generation_config={"response_mime_type": "application/json"})
            return {"status": "ONLINE", "model": "gemini-1.5-flash", "response": response.text}
        except Exception as e:
            return {"status": "ERROR", "error": str(e)}

if __name__ == "__main__":
    ai = GeminiConsultant()
    print(ai.test_connection())
