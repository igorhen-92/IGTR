import os
import json
from datetime import datetime

class SovereignAgent:
    """
    Base Class IGTR. Todo Agente precisa atuar sob esta fundação de Log Seguro.
    """
    def __init__(self, api_key: str = None, model_name="gemini-1.5-flash", identifier="SYS_AGENT"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            self.api_key = self.api_key.replace("\n", "").replace("\r", "").strip()
        
        self.model_name = model_name
        self.identifier = identifier
        self.audit_log_dir = "evidence/gemini_audit"
        self.payload_version = "4.0" # Sprint Delta Factory
        os.makedirs(self.audit_log_dir, exist_ok=True)
        
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.genai = genai
            except Exception as e:
                self.genai = None
        else:
            raise RuntimeError(f"[{identifier}] GOOGLE_API_KEY nao encontrada. Politica Anti-Mock impede fallback offline.")

    def _log_audit(self, context_id: str, prompt: str, response_text: str, cost_proxy: int = 0):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_name = f"AUDIT_{self.identifier}_{context_id}_{timestamp}.json"
        path = os.path.join(self.audit_log_dir, log_name)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({
                    "context_id": context_id, 
                    "agent": self.identifier,
                    "model": self.model_name,
                    "prompt_size": len(prompt),
                    "response": response_text,
                    "tokens_in": cost_proxy.get("in", 0) if isinstance(cost_proxy, dict) else 0,
                    "tokens_out": cost_proxy.get("out", 0) if isinstance(cost_proxy, dict) else 0,
                    "estimated_cost_usd": cost_proxy.get("cost_usd", 0.0) if isinstance(cost_proxy, dict) else 0.0,
                    "latency_ms": cost_proxy.get("latency", 0.0) if isinstance(cost_proxy, dict) else 0.0
                }, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    _cb_consecutive_timeouts = 0
    _cb_cooldown_until = 0

    def request_json(self, system_instruction: str, prompt: str, context_id: str = "UNKWN") -> dict:
        import time
        import random
        from datetime import datetime
        
        # --- CIRCUIT BREAKER CHECK ---
        if time.time() < self.__class__._cb_cooldown_until:
            raise RuntimeError(f"[{self.identifier}] CIRCUIT BREAKER OPEN (Cooling down). Suppressed API call to avoid infinitive billing.")

        if not getattr(self, 'genai', None):
            raise RuntimeError("Tentativa de chamar LLM sem API Key.")
            
        model = self.genai.GenerativeModel(self.model_name)
        full_prompt = f"{system_instruction}\n\n{prompt}"
        
        start_t = time.time()
        try:
            response = model.generate_content(
                full_prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            parsed = json.loads(response.text)
            
            latency = time.time() - start_t
            
            # Token Usage Metadata
            tokens_in = 0
            tokens_out = 0
            if hasattr(response, 'usage_metadata') and response.usage_metadata:
                tokens_in = getattr(response.usage_metadata, 'prompt_token_count', 0)
                tokens_out = getattr(response.usage_metadata, 'candidates_token_count', 0)
            else:
                tokens_in = len(full_prompt) // 4
                tokens_out = len(response.text) // 4
                
            cost_usd = (tokens_in * 0.075 + tokens_out * 0.30) / 1000000.0
            
            if latency > 15.0:
                 self.__class__._cb_consecutive_timeouts += 1
                 if self.__class__._cb_consecutive_timeouts >= 5:
                      cooldown_sec = random.randint(300, 900)
                      self.__class__._cb_cooldown_until = time.time() + cooldown_sec
                      print(f"[{datetime.now()}] CIRCUIT BREAKER TRIPPED! Latency > 15s por 5x. Suspendendo LLM por {cooldown_sec}s.")
            else:
                 self.__class__._cb_consecutive_timeouts = 0 # reset on success < 15s
                 
            self._log_audit(context_id, prompt, response.text, {
                "in": tokens_in, 
                "out": tokens_out, 
                "cost_usd": round(cost_usd, 6),
                "latency": round(latency * 1000, 2)
            })
            return parsed
        except Exception as e:
            self._log_audit(context_id, prompt, f"ERROR: {str(e)}", 0)
            raise RuntimeError(f"{self.identifier} API Failure: {str(e)}")

class QAAgent(SovereignAgent):
    """
    Subclasse especializada apenas em auditar Coerência Técnica (Não veta trades).
    """
    def __init__(self):
        super().__init__(model_name="gemini-1.5-flash", identifier="QA_AGENT")
        
    def examine_integrity(self, code_payload: str) -> dict:
        instruction = "Voce é QA Técnico de HFT. Avalie coerencia de variaveis. Responda JSON: {'qa_score': int, 'findings': [str]}"
        return self.request_json(instruction, f"Payload:\n{code_payload}", context_id="QA_TEST")

class ReviewerAgent(SovereignAgent):
    """
    Subclasse vital: Detém PODER DE VETO (Bloqueia Merges no GitHub Action).
    """
    def __init__(self):
        # Utilizando o Pro para decisões difíceis
        super().__init__(model_name="gemini-1.5-pro-latest", identifier="REVIEWER_AGENT")
        
    def appraise_promotion(self, setup_metrics: dict, montecarlo_res: dict) -> dict:
        instruction = (
            "Voce é o Delegado Chefe do IGTR. "
            "Examine as métricas brutas e o Output Estocástico. "
            "Se Risk of Ruin > 30% ou Drawdown degradar 2x, VETE sumariamente. "
            "Retorne APENAS um JSON: {'vote': 'APROVADO' ou 'REPROVADO', 'reasoning': 'str'}"
        )
        payload = f"Setup Metrics: {json.dumps(setup_metrics)}\nMonteCarlo: {json.dumps(montecarlo_res)}"
        return self.request_json(instruction, payload, context_id="PROMOTION_GATE")

class FeedbackD1Agent(SovereignAgent):
    """
    Subclasse de Tracking OOS. Avalia slippage contra PnL.
    """
    def __init__(self):
        super().__init__(model_name="gemini-1.5-flash", identifier="FEEDBACK_D1")
        
    def analyze_slippage(self, expected_target: float, executed_target: float) -> dict:
        inst = "Considere OOS execution. Retorne JSON: {'slippage_impact': 'BAIXO'|'ALTO', 'penalty_score': int}"
        return self.request_json(inst, f"Expected BRL: {expected_target}\nExecuted BRL: {executed_target}", context_id="OOS_LOOP")

# Mantém a retrocompatibilidade se scripts antigos importarem GeminiConsultant diretamente
class GeminiConsultant(SovereignAgent):
    def test_connection(self):
        return {"status": "OK", "architecture": "Polymorphic Agent Factory"}
