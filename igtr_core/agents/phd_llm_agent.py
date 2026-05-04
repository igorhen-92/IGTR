import os
import json
import logging
from typing import Dict, Any, Tuple
from igtr_core.schemas import VariantPolicy, MetricSummary

logger = logging.getLogger(__name__)

KARPATHY_SYSTEM_PROMPT = """
VOCE E O AGENTE PHD DO IGTR.
KARPATHY SKILLS ATIVADAS:
1. Surgical Edits: Mude apenas 1 ou 2 parametros do JSON original. Nao reescreva arquiteturas.
2. Goal-Driven: Seu objetivo e aumentar o DSR (Deflated Sharpe Ratio). Nao crie mutacoes inuteis.
3. Explicit Assumptions: Forneca um ai_request_log claro com o trade-off da sua mudanca.

Retorne EXATAMENTE UM JSON com as chaves que deseja sobreescrever no VariantPolicy, incluindo 'ai_request_log'.
"""

def generate_mutation_via_llm(baseline: VariantPolicy, metrics: MetricSummary) -> Tuple[Dict[str, Any], str]:
    """
    Roteia o pedido de mutacao para OpenAI, Gemini ou Mock dependendo da env var.
    """
    openai_key = os.environ.get("OPENAI_API_KEY")
    gemini_key = os.environ.get("GEMINI_API_KEY")
    
    prompt = f"Baseline Metrics: DSR={metrics.dsr}, WR={metrics.win_rate}, Trades={metrics.total_trades}. Mutation target."
    
    if openai_key:
        return _call_openai(openai_key, baseline, prompt)
    elif gemini_key:
        return _call_gemini(gemini_key, baseline, prompt)
    else:
        logger.warning("Nenhuma API Key (OPENAI ou GEMINI) encontrada. Usando Agente PhD Mockado (Surgical Determinista).")
        return _call_mock(baseline)

def _call_openai(api_key: str, baseline: VariantPolicy, prompt: str) -> Tuple[Dict[str, Any], str]:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        # In a real run, we enforce JSON format
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={ "type": "json_object" },
            messages=[
                {"role": "system", "content": KARPATHY_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]
        )
        content = response.choices[0].message.content
        data = json.loads(content)
        log = data.pop("ai_request_log", "OpenAI mutation generated.")
        return data, log
    except Exception as e:
        logger.error(f"OpenAI Call Failed: {e}")
        return {}, str(e)

def _call_gemini(api_key: str, baseline: VariantPolicy, prompt: str) -> Tuple[Dict[str, Any], str]:
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash", system_instruction=KARPATHY_SYSTEM_PROMPT)
        
        # Config generation to output JSON
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(response_mime_type="application/json")
        )
        data = json.loads(response.text)
        log = data.pop("ai_request_log", "Gemini mutation generated.")
        return data, log
    except Exception as e:
        logger.error(f"Gemini Call Failed: {e}")
        return {}, str(e)

def _call_mock(baseline: VariantPolicy) -> Tuple[Dict[str, Any], str]:
    # Hardcoded surgical edits for local testing without spending API tokens
    # Just bumps TP1 and logs explicit assumption
    new_tp1 = baseline.tp1_r + 0.5
    assumption = f"Assumption (MOCK): Aumentado TP1 de {baseline.tp1_r} para {new_tp1} para melhorar payoff (Goal-Driven)."
    return {"tp1_r": new_tp1}, assumption
