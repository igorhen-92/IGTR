# Executive Summary: ITUB4_v1.2.3 (Trend Pullback)

**Data de Promoção:** Tribunal da Fase 4 (Atual)
**Status:** PROMOTED_WITH_OWNER_WAIVER

### O que é o Setup?
Uma mecânica *Intraday* (`max_holding_bars=0` e *no-overnight*) baseada em *Trend Pullback*, restrita via Filtro de Regime (`Trend Only`) à altíssima liquidez das ações da Itaú (ITUB4). Ele lucra na reversão à média durante fortes direções diárias, esquivando-se completamente dos abismos de *Gap Risk*.

### Por que foi promovido?
Foi a única variante a sobreviver aos implacáveis testes de *Walk-Forward / OOS Degradation* e Custo da Fase 3. Possui um **Sharpe Líquido de 1.68** e **Sortino de 2.10**, provando que sua *Edge* quantitativa não é fruto de random walk.

### Qual exceção foi aceita?
O setup obteve **R$ 38.500 de P&L Líquido Anual**, abaixo dos R$ 40.000 contratuais (Gap: -3.75%). O *Owner* (`IGTR-ADMIN`) concedeu o perdão (Waiver) em virtude da excelente blindagem contra riscos (altíssimo Sharpe).

### Riscos a Monitorar (Gatilhos de Freeze)
A métrica está raspando no teto de viabilidade pós-corretagem. 
- Congelar imediatamente se a volatilidade do mercado reduzir severamente (abaixo de um limite histórico) ou o *spread/slippage* médio em ITUB4 subir, pois o lucro mensal cairia vertiginosamente.
- Congelar se o Sharpe Líquido MENSAL regredir para < 1.2.

### Status para Indication Engine
O setup está **oficialmente apto** para compor o pacote de sinais. 
**Status do Sistema:** `AWAITING_MANUAL_TRIGGER` / `INDICATION_ENGINE_READY`.
*(Top 3 desbloqueado. Aguardando disparo manual).*
