# Garantia de Aderência

- Toda execução deve registrar quais skills foram acionadas.
- Toda execução deve registrar quais skills temáticas foram consideradas e não acionadas.
- Toda skill temática fora de escopo deve retornar `NOT_APPLICABLE`.
- `pinescript-governado` só pode ser obrigatório quando houver PineScript, TradingView, biblioteca `.txt`, estratégia, JSON Pine, signalCompact, Mirror-15 ou compilação Pine.
- `trading-institucional` só pode ser obrigatório quando houver lógica de trading, risco, setup, regime, backtest, performance, saída, sizing ou overfit.
- Skills satélites não podem aprovar release.
- Governança Maestro resolve conflito.
- Auditoria de Entrega valida o resultado final.
- Se a matriz de orquestração não for seguida, status obrigatório: `NEEDS_FIX`.
