# Database Schema Audit
**Environment:** Render PostgreSQL (PROD)

## Tabelas Encontradas (igtr schema)
- `setup_versions`
- `setup_trades`
- `setup_parameter_bounds`

## Tabelas Ausentes
- `metric_snapshots` (BLOQUEANTE)
- `setup_promotions`

## Integridade
A tabela `setup_trades` tem zero linhas (N=0). O schema garante os FKs e NOT NULLs rigorosamente (impediu seeds falsos), mas sem migração da estrutura da Matrix, a arquitetura está incompleta.
