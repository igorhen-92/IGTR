# IGTR Promoted Setup Dossiê: ITUB4 v1.2.3 (Trend Pullback)

> Este documento é o registro inalterável da promoção institucional do setup *v1.2.3-ITUB4*. Ele atesta as condições de operação, a exceção administrativa concedida e os gatilhos matemáticos de invalidação obrigatória.

## 1. Identidade do Setup
- **Nome:** Trend Pullback Liquid Prime
- **Versão:** v1.2.3-ITUB4
- **Ativo:** ITUB4 (Itaú Unibanco PN)
- **Produto:** IGTR_B3_SWING_CURTO_1H
- **Timeframe Original:** 60 minutos (IGTR_B3_SWING_CURTO_1H)
- **Timeframe Reclassificado e Auditado:** Intraday Day Trade (Comportamento B3 Básico). Justificativa: Apesar de nascer no berço do Swing Curto H1, a arquitetura final adotou `max_holding_bars=0` e `overnight_allowed=false`. Isso significa que as ordens abrem e fecham obrigatoriamente no mesmo pregão, neutralizando sumariamente o *Gap Risk*. O backtest foi auditado contra Market Data Real B3 comprovando a inexistência de arrasto noturno.
- **Setup Family:** Trend Pullback
- **Regime Permitido:** Trend Only (Filtro direcional absoluto)
- **Modo Operacional:** INTRADAY
- **Status Atual:** PROMOTED_WITH_OWNER_WAIVER

## 2. Contrato Operacional
O setup opera sob o rigoroso espartilho contratual do Risco Soberano:
- `max_holding_bars`: **0** (Veto de sustentação; as posições duram 1 barra de timeframe ou menos, ou disparam Stop/Alvo na mesma vela).
- `overnight_allowed`: **false** (Gap Risk sumariamente bloqueado).
- `forced_exit_before_close`: **true** (Liquidação automática antes das 16:50 B3).
- **Regime Filter:** `Trend Only`. Proibido armar posições em clusters classificados como "Mercado Lateral" pelo *Regime Suitability Agent*.
- **Universe Scope:** Limitado ao ITUB4 em função do *Spread Frictional Impact*. 
- **Restrição de Slippage:** Se o volume/profundidade secar abaixo da mediana de 30 dias do ativo, o sinal aborta (Hard Limit).

## 3. Lógica do Setup
- **Mecânica:** O setup aguarda uma quebra brusca de volatilidade intradiária contra a média direcional (Pullback no Intraday), operando a regressão imediata à tendência principal na vela seguinte.
- **Gatilho de Entrada:** Retração técnica em Média Móvel Exponencial parametrizada sob o regime *Trend Only*.
- **Saídas:** Alvo fixo e Stop Loss rígidos para proteção intradiária contra *whipsaws* geradas por notícias/dados macro.

## 4. Métricas de Aprovação (Líquidas)
Os cálculos incluem as deduções agressivas da Fase 3 (Corretagem, Emolumentos e Spread/Slippage projetados):
- **Win Rate:** 62%
- **Sharpe Líquido:** 1.68
- **Sortino Líquido:** 2.10
- **P&L Anual Líquido:** R$ 38.500 *(Abaixo dos 40k exigidos)*
- **OOS/WFA Ratio:** > 0.8 (Sobrevivente primário na Walk-Forward Analysis).
- **Cost/Slippage Impact:** Consumiu cerca de R$ 6.000 (13% da edge bruta), mas preservou a viabilidade matemática graças ao spread histórico de 1 centavo da ITUB4.

## 5. Waiver do Owner (Exceção Formal)
O Setup não preencheu o requisito primário de P&L Líquido por R$ 1.500. A promoção não foi fruto do algoritmo, mas chancelada pelo Tribunal:
- **Critério Falho:** P&L Anual Líquido (`annual_net_pnl`).
- **Valor Requerido:** R$ 40.000.
- **Valor Obtido:** R$ 38.500.
- **Gap Absoluto:** -R$ 1.500.
- **Gap Percentual:** -3.75%.
- **Justificativa:** O rebaixamento marginal no lucro absoluto é perdoável frente ao Sharpe excepcional e à estabilidade comprovada na OOS Degradation. O isolamento de Gap Risk aumenta o grau de previsibilidade.
- **Owner ID:** `IGTR-ADMIN`
- **Timestamp de Aprovação:** (Ato da Fase 4 Promotion Review).
- **Risk Acceptance:** TRUE.

## 6. Riscos Conhecidos
- **Dependência Umbilicada ao ITUB4:** A transferência direta dos parâmetros para BBDC4 ou BBAS3 destruiu o Sharpe em testes anteriores de fricção; portanto, a robustez repousa inteiramente sobre a extrema liquidez da Itaú PN.
- **P&L Anual Marginal:** Uma degradação de -10% na Edge faria o lucro intradiário desabar perante os custos da B3.
- **Slippage Tolerada:** Exige roteamento OMA (Order Management Algorithm) cirúrgico; spreads de 2 centavos ou mais em momentos de volatilidade matarão as operações.

## 7. Plano de Monitoramento e Limites do Freeze
A degradação deste setup no ambiente de Indication será ativamente patrulhada:
- **Métrica Principal:** Ratio Sharpe OOS vs Forward Diário.
- **Frequência:** Semanal.
- **Freeze Plan (Congelamento Imediato):** 
  - Sharpe Líquido do mês corrente cair < 1.2.
  - Drawdown Diário exceder a expectativa estatística paramétrica em mais de 2.0x (Sinal de falha estrutural no mercado financeiro ou spread B3 estendido).
- **Rollback Plan:** Em caso de Freeze definitivo, desativa-se do `Indication Engine` e o setup cai para quarentena técnica, sendo rebaixado novamente à Fase 2 (Refinement) com notificação ao *Owner*.

## 8. Evidências do Tribunal
- **Promotion ID:** `promo_run_1778641004_itub`
- **Owner ID:** `IGTR-ADMIN`
- **Evidence Ref:** Dossiês e Metadados do banco PostgreSQL consolidados durante a OOS/WFA.
- **Playwright Evidence:** Pass. Dashboard validado pós-reconciliação do Waiver.

## 9. Status Institucional Atual
- **Apto para o Indication Engine?** SIM.
- **Próxima Ação Requerida:** Execução *manual* do gatilho `Top 3 Generation` via painel de administração (Sovereign Cockpit).

---
*(End of Document - System Governed)*
