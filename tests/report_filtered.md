# RELATÓRIO FINAL D+0 (AUDITORIA DE PERFORMANCE IGTR)

**Data:** 2026-04-22
**Fonte:** Motor Pandas vs. Google Sheets (Unindo Sinais de Sistema e Outputs Telegram)

## 📊 1. MÉTRICAS GLOBAIS CONSOLIDADAS

* **Total de Posições Encerradas Hoje:** `0`
* **Taxa de Acerto (Winrate):** `0.00%`
* **Trades Vencedores / Perdedores:** `0W / 0L`
* **PNL Financeiro Total Consolidado (D+0):** `R$ 0.00`


## 🛡️ 3. OBSERVAÇÕES E CORREÇÕES LOGICAS
1. Identificamos e corrigimos que no início do D+0, o extrator ignorava os encerramentos nativos do TradingView (sistemas que alteravam a coluna B para 'CLOSED'). Esta falha lógica mascarava seu Winrate Sistêmico.
2. Múltiplos alertas recebidos pós 10h da manhã que fecharam via TradingView (ex: CEAB3, YDUQ3) não preencheram `QuantidadeExecutada` nas colunas do Telegram (vazio por falta de input manual), forçando o Motor PNL a arbitrar a exposição ou simular impacto com lotes nominais.
