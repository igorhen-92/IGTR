# P&L and Metrics Lineage Audit

| Métrica | Valor Apresentado | Tabela/Fonte | Fallback? | Reproduzível? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P&L Líquido | 38.500 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Win Rate | 62% | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Sharpe | 1.68 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Sortino | 2.10 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |

**Tratamento P0:** Todas as métricas acima devem ser removidas da UI/API e substituídas por `BLOQUEADO / N/A` até que queries reais na tabela `setup_trades` sejam implementadas.
