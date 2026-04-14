# ADR 0004: Daily Swing Trade Reporting and Portfolio Sizing (Wave 1.9)

## Contexto

Com o IGTR operacional e validado em ambiente soberano (Wave 1.7/1.8), o próximo passo institucional é a conversão de backtests em planos de execução diários. A diretoria exige que a seleção de ativos e setups não seja discricionária, mas baseada em mérito quantitativo puro, com gestão de risco rígida para uma carteira de R$ 15.000.

## Decisão

Adotamos a **Wave 1.9: Sovereign Daily Reporting Engine**.

1.  **Composite Scoring**: Implementação de um score ponderado que equilibra Retorno (PF, WR), Risco (Sharpe, RF) e Confiança Estatística (Trade Count, Robustness/Stability). Setups com menos de 100 trades são penalizados para evitar overfit.
2.  **Equal Capital Allocation**: Para capital de R$ 15.000, adotamos alocação equalizada (R$ 1.875 por posição) com teto de 8 posições. Isso garante diversificação mínima para swing trade institucional.
3.  **Position Sizing de Risco**: O tamanho final de cada posição é o menor entre a alocação de capital e o limite de risco de 2% por trade (R$ 300).
4.  **Zonas de Decisão Dinâmicas**: Utilização do **ATR (Average True Range)** de 20 períodos para definir zonas de entrada (+- 0.3 ATR), confirmação (+0.5 ATR) e invalidação (Stop Loss fixado pelo setup).
5.  **Exposição Híbrida**: Permissão de posições LONG e SHORT simultâneas, com exposição total de mercado (Net Exposure) monitorada.

## Status

**ACEITO**

## Consequências

-   **Positivas**: Eliminação do viés emocional; planos de execução prontos às 08:30; auditabilidade total de "por que entramos nesse trade".
-   **Negativas**: Em ativos de alta volatilidade ou preço nominal elevado, a posição pode ser reduzida a apenas 1-2 ações para respeitar o risco de 2%.

## Referência
- task_master.md (Block N)
- implementation_plan_master.md (Wave 1.9)
- evidence/daily_reports/
