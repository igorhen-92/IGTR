# Development Gap Audit

## 1. Hardcodes Identificados
- `38500` / `62%` / `1.68` / `OWNER_NEAR_MISS_WAIVER` ativos em `src/dashboard/routers/sovereign.py`. Status: **ATIVO_BLOQUEANTE** (Ação: DEVE_REMOVER).
- Textos estáticos no HTML (`sovereign_cockpit.html`). Status: **ATIVO_BLOQUEANTE**.

## 2. Mocks / Placeholders
- Vários JSONs antigos contendo "MOCK" ou "SEED" na pasta `dashboard/data`. Status: **INATIVO_LEGADO** (Ação: ARQUIVAR).

## 3. Testes Faltantes
- Nenhum teste CI detectou que a tabela `metric_snapshots` não existe.
- Nenhum data contract test para garantir que P&L deriva de trades reais.
