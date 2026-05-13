# Institutional Remediation Plan

## P0 - Bloqueantes Imediatos
1. **Remover Fallbacks:** Limpar `sovereign.py` para não injetar métricas estáticas.
2. **Dashboard UI:** Injetar "N/A" ou banner "BLOQUEADO" se as métricas falharem.
3. **Migração:** Criar Alembic migration para `metric_snapshots`.
4. **Indication Engine Gating:** Adicionar IF check duro: `if setup_trades_count == 0: raise DataLineageError()`.

## P1 - Integridade
1. **Data Contract Tests:** Implementar rotina que recusa HTTP 200 se a agregação de trades não bater com o P&L.
