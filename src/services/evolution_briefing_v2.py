import json
from typing import Dict, Any, List

class EvolutionBriefingServiceV2:
    """
    Camada B Institucional:
    Comprime o output das 30 métricas calculadas na Camada A
    gerando um Briefing exato e sem ruídos para o Gemini Flash.
    """
    def __init__(self):
        self.version = "v2.0"

    def compile_briefing(self, setup_id: str, asset: str, metrics: Dict[str, Any], historical_metadata: Dict[str, Any], baseline_json: Dict[str, Any] = None) -> str:
        """
        Gera o documento de Briefing para envio à LLM.
        """
        # Extração das 5 forças (métricas acima da média do modelo/mercado)
        forcas = self._extract_top_strengths(metrics)
        # Extração das 5 fraquezas (métricas de risco ou abaixo da média)
        fraquezas = self._extract_top_weaknesses(metrics)
        
        # Win/Loss patterns seriam extraídos do histórico
        win_patterns = historical_metadata.get("win_patterns", ["Sem dados estruturais suficientes"])
        loss_patterns = historical_metadata.get("loss_patterns", ["Volatilidade inter-day não mapeada"])
        
        briefing = f"""# SETUP EVOLUTION BRIEFING - {setup_id}
## METADADOS E CONTEXTO
- Ativo: {asset}
- Setor: {historical_metadata.get('sector', 'N/A')}
- Regime Atual: {historical_metadata.get('current_regime', 'LATERAL')}
- Restrições da Fase: {historical_metadata.get('phase_constraints', 'Nenhuma')}

## BASELINE (CAMADA A - ESTATÍSTICA PhD/INSTITUCIONAL)
- Win Rate: {metrics.get('win_rate', 0)*100:.2f}%
- Profit Factor: {metrics.get('profit_factor', 0):.2f}
- Sharpe / DSR: {metrics.get('sharpe', 0):.2f} / {metrics.get('dsr', 0):.2f}
- Risco de Ruína (Kelly Proxy): {metrics.get('risk_of_ruin', 0)*100:.2f}%
- CPCV Stability %: {metrics.get('cpcv_stability', 0)*100:.2f}%
- Entry/Exit Efficiency: {metrics.get('entry_eff', 0):.2f} / {metrics.get('exit_eff', 0):.2f}
- Degradation IS/OOS: {metrics.get('deg_isoos', 0)*100:.2f}%

## 5 MAIORES FORÇAS IDENTIFICADAS NA SÉRIE
"""
        for i, f in enumerate(forcas, 1):
            briefing += f"{i}. {f}\n"

        briefing += "\n## 5 MAIORES FRAQUEZAS / HIGHS-RISKS\n"
        for i, w in enumerate(fraquezas, 1):
            briefing += f"{i}. {w}\n"

        briefing += "\n## PADRÕES ESTRUTURAIS DE RESULTADO\n"
        briefing += f"- PADRÕES VENCEDORES COMUNS: {', '.join(win_patterns)}\n"
        briefing += f"- PADRÕES PERDEDORES (DRAG): {', '.join(loss_patterns)}\n"
        
        briefing += "\n## FEEDBACK DE PRODUÇÃO (EVIDENCE D+1 REVIEWS)\n"
        briefing += "As seguintes falhas estruturais ocorreram recentemente:\n"
        falhas = historical_metadata.get("dplus1_failures", ["Nenhuma falha recente registrada."])
        for f in falhas:
            briefing += f"- {f}\n"

        briefing += "\n## DIRETRIZES DE EVOLUÇÃO (LOGIC MUTATION - ARQUITETURA UNIVERSAL)\n"
        briefing += "Com base nas fraquezas estatísticas e NAS FALHAS DE D+1, formule UMA mutação lógica profunda aderente ao BLUEPRINT UNIVERSAL.\n"
        briefing += "A mutação gerada no seu JSON ('mutacao') DEVE OBRIGATORIAMENTE possuir as 15 chaves da Arquitetura Universal do TradingView. Nenhuma etapa pode ser omitida (Regra Inviolável 9.3 do PRD):\n"
        briefing += "1. AdaptadorMercadoPro: Adaptação por mercado, região e microestrutura.\n"
        briefing += "2. PerfilEstrategiaPro: Horizonte e estilo operacional.\n"
        briefing += "3. SinaisPro: Funções de detecção de oportunidade pura e gatilhos (ex: rsi_period, sma_fast).\n"
        briefing += "4. MacroContextoPro: Filtros macroeconômicos e ambientais amplos.\n"
        briefing += "5. ContextoGrupoPro: Força relativa por setor/grupo.\n"
        briefing += "6. ContextoPro: Filtros de regime local, volatilidade e tendência (ex: trend_filter, volatility_min).\n"
        briefing += "7. QualidadePro: Confirmação de anomalias que validam o sinal (ex: min_volume, pf_local).\n"
        briefing += "8. AvaliacaoPro: Decisão operacional e scoring final da oportunidade.\n"
        briefing += "9. PoliticaRiscoPro: Governança de alavancagem ('leverage'), budget e capital.\n"
        briefing += "10. PoliticaParametrosPro: Restrições dinâmicas de parâmetros.\n"
        briefing += "11. ExecucaoPro: Ordem de execução, spread ou slippage mechanics.\n"
        briefing += "12. SaidasPro: Gestão de posições, Take Profit ('tp_pct'), Stop Loss ('sl_pct') e Trailing.\n"
        briefing += "13. RegistrosPro: Telemetria e metadados de auditoria do trade.\n"
        briefing += "14. Labs: (Atribuição passiva - o VCORE aplicará Robustez/Overfit nesta camada).\n"
        briefing += "15. PublicacaoPro: (Atribuição passiva - Registro final pós-auditoria).\n"
        briefing += "ATENÇÃO: Toda mutação proposta nessas chaves deve conter parâmetros que possam ser convertidos pelo VCORE em kwargs de simulação vetorial.\n"
        briefing += "MANDATO DE CÓDIGO FONTE (PINE SCRIPT): Além das 15 chaves JSON com os parâmetros matemáticos, você deve OBRIGATORIAMENTE gerar uma 16ª chave raiz chamada 'pine_script_orchestrator'.\n"
        briefing += "Dentro de 'pine_script_orchestrator', você deve escrever o CÓDIGO-FONTE REAL EM PINE SCRIPT (v5) que orquestra a integração entre todas as bibliotecas citadas para este setup específico. O código deve importar as bibliotecas e acionar a entrada e saída.\n"
        briefing += "O JSON de saída deve ser o verdadeiro espelho da Arquitetura Modular de 15 passos + o código orquestrador Pine.\n"
        
        if baseline_json:
            briefing += "\n## ESTRUTURA ATUAL / BASELINE JSON\n"
            briefing += "Abaixo está a arquitetura atual exata que gerou as métricas informadas. Você DEVE retornar esta mesma estrutura, modificando apenas 1 ou 2 valores numéricos nos nós pertinentes para corrigir as fraquezas.\n"
            briefing += f"```json\n{json.dumps(baseline_json, indent=2)}\n```\n"
        
        return briefing

    def _extract_top_strengths(self, metrics: Dict[str, Any]) -> List[str]:
        strengths = []
        if metrics.get('profit_factor', 0) > 1.5: strengths.append("Edge de retorno forte (PF > 1.5)")
        if metrics.get('sharpe', 0) > 1.0: strengths.append("Volatilidade baixa nos retornos (Sharpe Alto)")
        if metrics.get('cpcv_stability', 0) > 0.8: strengths.append("Sistema altamente estável no cross-validation (Resistente)")
        if metrics.get('entry_eff', 0) > 0.7: strengths.append("Timing de entrada excelente (Entry Efficiency Alta)")
        if metrics.get('risk_of_ruin', 1) < 0.05: strengths.append("Risco de Ruína quase nulo (Manejo conservador natural)")
        
        while len(strengths) < 5: strengths.append("Robustez genérica estatística")
        return strengths[:5]

    def _extract_top_weaknesses(self, metrics: Dict[str, Any]) -> List[str]:
        weaknesses = []
        if metrics.get('max_drawdown', 0) < -0.2: weaknesses.append("Drawdown severo (Excedendo limites de -20%)")
        if metrics.get('win_rate', 1) < 0.35: weaknesses.append("Taxa de acerto prejudicial ao psicológico mecânico (WR < 35%)")
        if metrics.get('deg_isoos', 0) > 0.3: weaknesses.append("Degradação forte Out-of-Sample (Indício de Curve Fitting)")
        if metrics.get('exit_eff', 1) < 0.3: weaknesses.append("Timing de saída ineficiente (deixando muito dinheiro na mesa)")
        if metrics.get('dsr', 1) < 0.5: weaknesses.append("Deflated Sharpe indicando falsos positivos na descoberta estatística")
        
        while len(weaknesses) < 5:  weaknesses.append("Risco genérico de latência/mercado")
        return weaknesses[:5]
