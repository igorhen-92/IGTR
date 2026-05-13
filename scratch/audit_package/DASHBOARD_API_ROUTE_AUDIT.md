# Dashboard API Route Audit

## Rota: `/api/v5/sovereign/promoted`
- **Tabela alvo:** `setup_versions`
- **Fallback injetado:** SIM (`metrics` field injects static values).
- **Ação Obrigatória:** Remover dict de métricas e retornar `status: BLOCKED_DATA_MISSING`.

## Rota: `/api/v5/sovereign/metrics`
- **Tabela alvo:** `metric_snapshots`
- **Falha real:** Erro 500 ou listagem vazia porque a tabela não existe.
- **Ação Obrigatória:** Tratar e retornar schema health error explícito.
