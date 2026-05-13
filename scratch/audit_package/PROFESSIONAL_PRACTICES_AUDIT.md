# Professional Practices Audit

## A) Banco de Dados
- **Migrations:** Existentes (Alembic), porém incompletas (falta `metric_snapshots`).
- **Constraints/FKs:** Rígidas em `setup_trades`, o que impediu o seed de mocks. (Ponto Positivo).

## B) API
- **Rotas com Fallback:** Rota `/promoted` injeta 62% e 1.68 no JSON caso a Engine não os forneça. Prática inaceitável.
- **HTTP 200 Masking:** Retorna 200 OK com P&L hardcoded em vez de 404/422 "Data Missing".

## C) Dashboard
- **Exibição:** Omitiu a flag "FALLBACK" no P&L. Exibe 38.5k como verdade.
- **Data Health:** Não demonstra esquema health no UI.

## D) Deploy
- **Render:** Sincronizado com o Github. Porém, sem migration automática no Render (schema desatualizado).

## E) Ciência Quantitativa
- **Reivindicações:** Promoted Setup atesta Sharpe 1.68 com amostra N=0 no banco de dados. Risco de auditoria matemática.
